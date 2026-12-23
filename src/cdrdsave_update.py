#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cdrDSave updater: check for and install updates from GitHub / npm.

Channels:
  * git checkout (has .git): fetch origin/main and fast-forward when the working
    tree is clean; refuses to run destructive operations (no reset/force).
  * npm installation (path inside node_modules): compare VERSION.txt with the
    version published on npm and run `npm install -g cdrdsave@latest`.
  * manual/portable copy: reports the GitHub releases URL; no automatic update.

The tool makes network calls only when explicitly invoked (CLI or the update
dialog opened from cdrDSave / cdrDSave.exe --update). It never reads or stores
tokens; git and npm use their own existing authentication.
"""

from __future__ import annotations

import argparse
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_SLUG = "sunpole/cdrDSave"
REPO_URL = f"https://github.com/{REPO_SLUG}"
NPM_PACKAGE = "cdrdsave"
TIMEOUT_CHECK = 60
TIMEOUT_APPLY = 180

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


class UpdateError(RuntimeError):
    """User-facing update error."""


def read_version(root: Path | None = None) -> str:
    root = root or ROOT
    try:
        value = (root / "VERSION.txt").read_text(encoding="utf-8").strip()
        return value or "0.0.0"
    except OSError:
        return "0.0.0"


def version_tuple(value: str) -> tuple[int, ...]:
    parts = tuple(int(x) for x in re.findall(r"\d+", str(value)))
    return parts or (0,)


def compare_versions(left: str, right: str) -> int:
    a, b = version_tuple(left), version_tuple(right)
    size = max(len(a), len(b))
    a = a + (0,) * (size - len(a))
    b = b + (0,) * (size - len(b))
    return (a > b) - (a < b)


def _trim(text: str, limit: int = 500) -> str:
    text = (text or "").strip()
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def _run(cmd: list[str], cwd: Path | None = None, timeout: int = TIMEOUT_CHECK):
    try:
        return subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except FileNotFoundError as exc:
        raise UpdateError(f"Не найдена команда: {cmd[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        raise UpdateError(f"Команда не ответила за {timeout} с: {cmd[0]}") from exc


def detect_channel(root: Path | None = None) -> str:
    root = Path(root or ROOT).resolve()
    if (root / ".git").exists():
        return "git"
    if "node_modules" in {part.lower() for part in root.parts}:
        return "npm"
    return "manual"


def _git(root: Path, *args: str, timeout: int = TIMEOUT_CHECK):
    return _run(["git", "-C", str(root), *args], timeout=timeout)


def _npm_command() -> str:
    name = "npm.cmd" if os.name == "nt" else "npm"
    found = shutil.which(name) or shutil.which("npm")
    if not found:
        raise UpdateError("npm не найден в PATH")
    return found


def _run_npm(args: list[str], timeout: int = TIMEOUT_CHECK):
    npm = _npm_command()
    if os.name == "nt" and npm.lower().endswith((".cmd", ".bat")):
        cmd = [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/c", npm, *args]
    else:
        cmd = [npm, *args]
    return _run(cmd, timeout=timeout)


def _base_result(root: Path, channel: str) -> dict:
    return {
        "ok": True,
        "status": "unknown",
        "channel": channel,
        "current_version": read_version(root),
        "latest_version": read_version(root),
        "can_apply": False,
        "applied": False,
        "message": "",
        "url": f"{REPO_URL}/releases",
    }


def _git_check(root: Path) -> dict:
    res = _base_result(root, "git")
    head_p = _git(root, "rev-parse", "HEAD")
    if head_p.returncode != 0:
        raise UpdateError("Не удалось определить локальный коммит: " + _trim(head_p.stderr))
    head = head_p.stdout.strip()
    res["current_commit"] = head[:8]

    fetch = _git(root, "fetch", "--quiet", "origin", "refs/heads/main:refs/remotes/origin/main")
    if fetch.returncode != 0:
        raise UpdateError("Не удалось получить данные с GitHub: " + _trim(fetch.stderr or fetch.stdout))

    remote_p = _git(root, "rev-parse", "origin/main")
    if remote_p.returncode != 0:
        raise UpdateError("Не найдена ветка origin/main: " + _trim(remote_p.stderr))
    remote = remote_p.stdout.strip()
    res["remote_commit"] = remote[:8]

    ver_p = _git(root, "show", "origin/main:VERSION.txt")
    if ver_p.returncode == 0 and ver_p.stdout.strip():
        res["latest_version"] = ver_p.stdout.strip()

    if head == remote:
        res["status"] = "up_to_date"
        res["message"] = f"Установлена последняя версия из GitHub (main = {head[:8]})."
        return res

    ancestor = _git(root, "merge-base", "--is-ancestor", "HEAD", "origin/main")
    dirty_p = _git(root, "status", "--porcelain")
    dirty = bool(dirty_p.stdout.strip())
    if ancestor.returncode != 0:
        res["status"] = "blocked"
        res["message"] = (
            "Локальная ветка разошлась с origin/main — автоматическое обновление отключено. "
            "Обновите вручную или устраните расхождение."
        )
        return res

    res["status"] = "update_available"
    res["can_apply"] = not dirty
    if dirty:
        res["message"] = (
            f"Доступно обновление main {head[:8]} → {remote[:8]}, но в проекте есть локальные "
            "изменения — автообновление недоступно до их фиксации/коммита."
        )
    else:
        res["message"] = (
            f"Доступно обновление из GitHub: main {head[:8]} → {remote[:8]} "
            f"(версия {res['current_version']} → {res['latest_version']})."
        )
    return res


def _git_apply(root: Path) -> dict:
    res = _git_check(root)
    if res["status"] == "up_to_date":
        res["ok"] = True
        res["applied"] = False
        return res
    if res["status"] != "update_available" or not res.get("can_apply"):
        res["ok"] = False
        return res

    previous = res["current_version"]
    merge = _git(root, "merge", "--ff-only", "origin/main", timeout=TIMEOUT_APPLY)
    if merge.returncode != 0:
        raise UpdateError("Не удалось применить обновление: " + _trim(merge.stderr or merge.stdout))
    new_version = read_version(root)
    res["ok"] = True
    res["applied"] = True
    res["status"] = "updated"
    res["previous_version"] = previous
    res["current_version"] = new_version
    res["latest_version"] = new_version or res.get("latest_version")
    res["message"] = (
        f"Обновление установлено: версия {previous} → {new_version}, "
        "перезапустите cdrDSave, чтобы использовать новую версию."
    )
    return res


def _npm_latest_version() -> str:
    proc = _run_npm(["view", NPM_PACKAGE, "version", "--json"])
    if proc.returncode != 0:
        detail = (proc.stderr or "") + "\n" + (proc.stdout or "")
        if "E404" in detail or "404 Not Found" in detail:
            raise UpdateError("Пакет cdrdsave ещё не опубликован в npm (E404).")
        raise UpdateError(
            "Не удалось проверить версию в npm (нет сети или registry недоступен): "
            + _trim(detail)
        )
    raw = proc.stdout.strip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = raw.strip('"')
    if isinstance(data, list):
        data = data[-1] if data else ""
    latest = str(data).strip()
    if not latest or latest == "undefined":
        raise UpdateError("npm не вернул версию пакета cdrdsave.")
    return latest


def _npm_check(root: Path) -> dict:
    res = _base_result(root, "npm")
    latest = _npm_latest_version()
    res["latest_version"] = latest
    comparison = compare_versions(latest, res["current_version"])
    if comparison > 0:
        res["status"] = "update_available"
        res["can_apply"] = True
        res["message"] = (
            f"В npm доступна версия {latest} (установлена {res['current_version']})."
        )
    else:
        res["status"] = "up_to_date"
        res["message"] = f"Установлена последняя версия из npm ({res['current_version']})."
    return res


def _npm_apply(root: Path) -> dict:
    res = _npm_check(root)
    if res["status"] == "up_to_date":
        res["ok"] = True
        res["applied"] = False
        return res

    previous = res["current_version"]
    latest = res["latest_version"]
    install = _run_npm(["install", "-g", f"{NPM_PACKAGE}@latest"], timeout=TIMEOUT_APPLY)
    if install.returncode != 0:
        raise UpdateError("npm install не выполнен: " + _trim(install.stderr or install.stdout))
    res["ok"] = True
    res["applied"] = True
    res["status"] = "updated"
    res["previous_version"] = previous
    res["current_version"] = latest
    res["message"] = (
        f"Обновление установлено через npm: версия {previous} → {latest}, "
        "перезапустите cdrDSave, чтобы использовать новую версию."
    )
    return res


def check_for_updates(root: Path | None = None) -> dict:
    root = Path(root or ROOT).resolve()
    channel = detect_channel(root)
    base = _base_result(root, channel)
    try:
        if channel == "git":
            return _git_check(root)
        if channel == "npm":
            return _npm_check(root)
        base["status"] = "unavailable"
        base["message"] = (
            "Автообновление доступно для git-клона GitHub или глобальной установки через npm. "
            "Для локальной копии скачайте новую версию с GitHub."
        )
        return base
    except UpdateError as exc:
        base["ok"] = False
        base["status"] = "error"
        base["message"] = str(exc)
        return base


def apply_update(root: Path | None = None) -> dict:
    root = Path(root or ROOT).resolve()
    channel = detect_channel(root)
    base = _base_result(root, channel)
    try:
        if channel == "git":
            return _git_apply(root)
        if channel == "npm":
            return _npm_apply(root)
        base["ok"] = False
        base["status"] = "unavailable"
        base["message"] = (
            "Автообновление недоступно для локальной копии. "
            "Используйте git clone GitHub или установку через npm (npm install -g cdrdsave)."
        )
        return base
    except UpdateError as exc:
        base["ok"] = False
        base["status"] = "error"
        base["message"] = str(exc)
        return base


def format_result(result: dict) -> str:
    lines = [
        f"cdrDSave {result.get('current_version', '?')} · канал: {result.get('channel', '?')}",
        f"Статус: {result.get('status', '?')} — {result.get('message', '')}",
    ]
    if (
        result.get("latest_version")
        and result.get("latest_version") != result.get("current_version")
        and result.get("status") in ("update_available", "updated")
    ):
        lines.append(f"Версия: {result.get('current_version')} → {result.get('latest_version')}")
    if result.get("current_commit") or result.get("remote_commit"):
        lines.append(
            f"Git: {result.get('current_commit', '?')} → {result.get('remote_commit', '?')}"
        )
    if result.get("url"):
        lines.append(f"Источник: {result['url']}")
    return "\n".join(lines)


# ---------- GUI dialog ----------

def run_gui() -> int:
    import ctypes
    import tkinter as tk
    from tkinter import messagebox

    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Sunpole.cdrDSave.Updater")
        except Exception:
            pass
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

    BG = "#121316"
    SURFACE = "#1a1c20"
    SURFACE2 = "#202329"
    SURFACE3 = "#282c34"
    BORDER = "#2a2d34"
    TEXT = "#f3f5f8"
    MUTED = "#a5acb8"
    SUBTLE = "#858c98"
    ACCENT = "#2b68df"
    ACCENT_HOVER = "#2e6de3"
    ACCENT_PRESS = "#2256bd"
    SUCCESS = "#57d17a"
    DANGER = "#ff7b72"
    FOCUS = "#b9d3ff"

    root = tk.Tk()
    root.title("Обновления — cdrDSave")
    root.configure(bg=BG)
    root.geometry("620x380")
    root.minsize(540, 340)
    icon_path = ROOT / "assets" / "app.ico"
    if icon_path.is_file():
        try:
            root.iconbitmap(default=str(icon_path))
        except Exception:
            pass

    f_title = ("Segoe UI Variable Display", 16, "bold")
    f_body = ("Segoe UI", 10)
    f_bold = ("Segoe UI", 10, "bold")
    f_small = ("Segoe UI", 9)
    f_btn = ("Segoe UI", 10, "bold")

    state = {"busy": False, "result": None}
    events: queue.Queue = queue.Queue()

    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=20, pady=(18, 0))
    tk.Label(header, text="Обновления cdrDSave", font=f_title, bg=BG, fg=TEXT).pack(anchor="w")
    tk.Label(
        header,
        text="Обновления приходят из GitHub (git-клон) или из npm (глобальная установка).",
        font=f_small, bg=BG, fg=MUTED,
    ).pack(anchor="w", pady=(3, 0))

    card = tk.Frame(root, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER)
    card.pack(fill="both", expand=True, padx=20, pady=(14, 0))
    inner = tk.Frame(card, bg=SURFACE)
    inner.pack(fill="both", expand=True, padx=14, pady=12)

    current_var = tk.StringVar(value=f"Установлена версия: {read_version(ROOT)}")
    status_var = tk.StringVar(value="Проверяю обновления…")
    details_var = tk.StringVar(value="")
    channel_var = tk.StringVar(value="")

    tk.Label(inner, textvariable=current_var, font=f_bold, bg=SURFACE, fg=TEXT, anchor="w").pack(fill="x")
    tk.Label(inner, textvariable=status_var, font=f_body, bg=SURFACE, fg=MUTED, anchor="w",
             justify="left", wraplength=540).pack(fill="x", pady=(8, 0))
    tk.Label(inner, textvariable=channel_var, font=f_small, bg=SURFACE, fg=SUBTLE, anchor="w",
             justify="left", wraplength=540).pack(fill="x", pady=(5, 0))
    tk.Label(inner, textvariable=details_var, font=f_small, bg=SURFACE, fg=SUBTLE, anchor="w",
             justify="left", wraplength=540).pack(fill="x", pady=(5, 0))

    buttons = tk.Frame(root, bg=BG)
    buttons.pack(fill="x", padx=20, pady=(12, 16))

    def make_button(parent, text, command, primary=False, width=None):
        btn = tk.Button(
            parent, text=text, command=command, font=f_btn if primary else f_body,
            relief="flat", bd=0, highlightthickness=1, padx=14, pady=7, cursor="hand2",
            takefocus=1, width=width,
        )
        btn._primary = primary
        btn._enabled = True

        def apply_colors(hover=False):
            if not btn._enabled:
                bg, fg, border = SURFACE, "#667085", BORDER
            elif primary:
                bg = ACCENT_HOVER if hover else ACCENT
                fg, border = "#ffffff", bg
            else:
                bg = SURFACE3 if hover else SURFACE2
                fg, border = TEXT, "#4a4f5c" if hover else "#3a3e48"
            btn.configure(bg=bg, fg=fg, activebackground=ACCENT_PRESS if primary else "#303540",
                          activeforeground=fg, highlightbackground=border, highlightcolor=FOCUS,
                          disabledforeground="#667085")

        def on_enter(_e):
            if btn._enabled:
                apply_colors(True)

        def on_leave(_e):
            apply_colors(False)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        btn.bind("<FocusIn>", lambda _e: apply_colors(False))
        btn.bind("<FocusOut>", lambda _e: apply_colors(False))
        btn._refresh = lambda: apply_colors(False)

        def set_enabled(enabled):
            btn._enabled = bool(enabled)
            btn.configure(state="normal" if btn._enabled else "disabled",
                          cursor="hand2" if btn._enabled else "arrow")
            apply_colors(False)

        btn.set_enabled = set_enabled
        apply_colors(False)
        return btn

    def start_check():
        if state["busy"]:
            return
        state["busy"] = True
        status_var.set("Проверяю обновления…")
        details_var.set("")
        check_btn.set_enabled(False)
        apply_btn.set_enabled(False)
        close_btn.set_enabled(False)

        def worker():
            events.put(("check", check_for_updates(ROOT)))

        threading.Thread(target=worker, daemon=True).start()

    def start_apply():
        if state["busy"] or not state["result"]:
            return
        res = state["result"]
        if res.get("status") != "update_available" or not res.get("can_apply"):
            return
        if not messagebox.askyesno(
            "Установить обновление",
            f"{res.get('message', '')}\n\nУстановить обновление сейчас?",
            parent=root,
        ):
            return
        state["busy"] = True
        status_var.set("Устанавливаю обновление…")
        check_btn.set_enabled(False)
        apply_btn.set_enabled(False)
        close_btn.set_enabled(False)

        def worker():
            events.put(("apply", apply_update(ROOT)))

        threading.Thread(target=worker, daemon=True).start()

    def poll():
        while True:
            try:
                kind, res = events.get_nowait()
            except queue.Empty:
                break
            state["busy"] = False
            state["result"] = res
            check_btn.set_enabled(True)
            close_btn.set_enabled(True)
            current_var.set(f"Установлена версия: {read_version(ROOT)}")
            status = res.get("status")
            msg = res.get("message", "")
            if not res.get("ok") and status in ("error", "unavailable"):
                status_var.set(msg)
            else:
                status_var.set(msg)
            channel = res.get("channel", "")
            extra = []
            if channel:
                extra.append(f"Канал: {channel}")
            if res.get("latest_version") and (
                res.get("status") in ("update_available", "updated") and res.get("latest_version") != res.get("current_version")
            ):
                extra.append(f"Версия: {res.get('current_version')} → {res.get('latest_version')}")
            elif res.get("current_version"):
                extra.append(f"Версия: {res.get('current_version')}")
            if res.get("current_commit"):
                extra.append(f"main: {res.get('current_commit')} → {res.get('remote_commit', '?')}")
            channel_var.set(" · ".join(extra))
            details_var.set(res.get("url", ""))
            can_apply = bool(res.get("can_apply")) and status == "update_available"
            apply_btn.set_enabled(can_apply and kind == "check")
            if kind == "apply":
                if res.get("ok") and res.get("applied"):
                    status_var.set(res.get("message", "Обновление установлено."))
                    messagebox.showinfo("Обновление установлено", msg + "\n\nПерезапустите cdrDSave.", parent=root)
                elif res.get("ok"):
                    status_var.set(res.get("message", "Обновление не требуется."))
                else:
                    status_var.set(res.get("message", "Не удалось установить обновление."))
        try:
            root.after(100, poll)
        except tk.TclError:
            pass

    check_btn = make_button(buttons, "Проверить обновления", start_check)
    check_btn.pack(side="left")
    apply_btn = make_button(buttons, "Установить обновление", start_apply, primary=True)
    apply_btn.pack(side="left", padx=(10, 0))
    apply_btn.set_enabled(False)
    close_btn = make_button(buttons, "Закрыть", root.destroy)
    close_btn.pack(side="right")

    root.after(150, start_check)
    root.after(100, poll)
    root.bind("<Escape>", lambda _e: root.destroy())
    root.mainloop()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Обновления cdrDSave: проверка и установка из GitHub (git) или npm."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="только проверить обновления")
    mode.add_argument("--apply", action="store_true", help="проверить и установить обновление")
    mode.add_argument("--gui", action="store_true", help="открыть окно обновлений")
    parser.add_argument("--json", action="store_true", help="вывести результат в JSON")
    args = parser.parse_args(argv)

    if args.gui:
        return run_gui()

    if args.apply:
        result = apply_update(ROOT)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(format_result(result))
        return 0 if result.get("ok") else 1

    result = check_for_updates(ROOT)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_result(result))
    if result.get("status") == "update_available":
        return 10
    return 0 if result.get("status") == "up_to_date" else 1


if __name__ == "__main__":
    sys.exit(main())
