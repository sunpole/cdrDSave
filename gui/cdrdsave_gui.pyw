#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Графическая оболочка для cdrdsave.py.

Тёмная рабочая среда в духе профессиональных графических редакторов:
крупные зоны по задаче, один главный акцент, детерминированный прогресс 1–100%
по реальным этапам, история последних 10 файлов.

Запускать через pythonw.exe / двойным щелчком по .pyw или ярлыку «cdrDSave»,
чтобы окно командной строки не появлялось.
"""

from __future__ import annotations

import ctypes
import json
import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox

GUI_DIR = Path(__file__).resolve().parent
ROOT_DIR = GUI_DIR.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
import cdrdsave as engine  # noqa: E402

APP_TITLE = "cdrDSave"
APP_USER_MODEL_ID = "Sunpole.cdrDSave"
ASSETS_DIR = ROOT_DIR / "assets"
ICON_PATH = ASSETS_DIR / "app.ico"


def _set_app_user_model_id():
    """Give the process a stable AUMID so Windows taskbar uses OUR window icon.

    Without an explicit AUMID, Windows may group pythonw.exe windows under an
    unrelated pinned shortcut (e.g. an old Python app / other pinned program).
    Must be called before tk.Tk() is created.
    """
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
        except Exception:
            pass
SETTINGS_PATH = Path(
    os.environ.get("CDRDSAVE_SETTINGS")
    or os.environ.get("CDR_DOWNGRADE_SETTINGS")
    or (Path(os.environ.get("APPDATA") or Path.home()) / "cdrdsave" / "settings.json")
)
VERSIONS = [str(v) for v in range(25, 10, -1)]  # 25..11
PRESET_VERSIONS = ("24", "19", "16")
OTHER_VERSIONS = tuple(v for v in VERSIONS if v not in PRESET_VERSIONS)
RECENT_LIMIT = 10

# Палитра: тёмная нейтральная база, один синий акцент, семантика только для статуса.
C = {
    "bg": "#121316",
    "surface": "#1a1c20",
    "surface_2": "#202329",
    "surface_3": "#282c34",
    "sidebar": "#181a1e",
    "border": "#2a2d34",
    "border_strong": "#3b3f49",
    "text": "#f3f5f8",
    "text_2": "#cbd1db",
    "muted": "#a5acb8",
    "subtle": "#858c98",
    "disabled": "#667085",
    "accent": "#4c8dff",
    "accent_light": "#9cc2ff",
    "accent_hover": "#6aa1ff",
    "accent_bg": "#2b68df",
    "accent_bg_hover": "#2e6de3",
    "accent_bg_press": "#2256bd",
    "accent_soft": "#1c2d49",
    "accent_soft_border": "#4c8dff",
    "success": "#57d17a",
    "success_bar": "#3fb950",
    "danger": "#ff7b72",
    "danger_soft": "#3a2226",
    "focus": "#b9d3ff",
}

# Шрифты создаются после tk.Tk(): Segoe UI Variable есть в Windows 11.
FONTS: dict[str, tkfont.Font] = {}


def _pick_family(candidates, fallback="Segoe UI"):
    families = set(tkfont.families())
    for name in candidates:
        if name in families:
            return name
    return fallback


def init_fonts():
    if FONTS:
        return
    display = _pick_family(["Segoe UI Variable Display", "Segoe UI", "Arial"])
    text = _pick_family(["Segoe UI Variable Text", "Segoe UI", "Arial"])
    mono = _pick_family(["Cascadia Mono", "Consolas", "Courier New"])
    FONTS.update(
        title=tkfont.Font(family=display, size=20, weight="bold"),
        subtitle=tkfont.Font(family=text, size=10),
        section=tkfont.Font(family=text, size=9, weight="bold"),
        card_title=tkfont.Font(family=text, size=11, weight="bold"),
        card_sub=tkfont.Font(family=text, size=9),
        hint=tkfont.Font(family=text, size=9),
        body=tkfont.Font(family=text, size=10),
        body_bold=tkfont.Font(family=text, size=10, weight="bold"),
        button=tkfont.Font(family=text, size=10, weight="bold"),
        button_small=tkfont.Font(family=text, size=9),
        link=tkfont.Font(family=text, size=9, weight="bold"),
        tile_num=tkfont.Font(family=display, size=20, weight="bold"),
        tile_sub=tkfont.Font(family=text, size=9),
        tile_check=tkfont.Font(family="Segoe UI Symbol", size=10, weight="bold"),
        badge=tkfont.Font(family=text, size=8, weight="bold"),
        percent=tkfont.Font(family=display, size=12, weight="bold"),
        elapsed=tkfont.Font(family=text, size=9),
        sidebar_title=tkfont.Font(family=text, size=11, weight="bold"),
        recent_name=tkfont.Font(family=text, size=9, weight="bold"),
        recent_path=tkfont.Font(family=text, size=9),
        chip=tkfont.Font(family=text, size=9, weight="bold"),
        estimated=tkfont.Font(family=display, size=10, weight="bold"),
        log=tkfont.Font(family=mono, size=9),
    )


def load_settings() -> dict:
    data = {}
    try:
        data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}

    recent = []
    seen = set()
    raw_recent = data.get("recent")
    if isinstance(raw_recent, list):
        for p in raw_recent:
            if isinstance(p, str) and p.strip():
                ap = os.path.abspath(p)
                key = os.path.normcase(ap)
                if key not in seen:
                    seen.add(key)
                    recent.append(ap)
    data["recent"] = recent[:RECENT_LIMIT]
    if str(data.get("last_version")) not in VERSIONS:
        data["last_version"] = "24"
    else:
        data["last_version"] = str(data["last_version"])
    return data


def save_settings(settings: dict) -> None:
    try:
        SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp = SETTINGS_PATH.with_suffix(".tmp")
        tmp.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, SETTINGS_PATH)
    except Exception:
        pass


# ---------- геометрия и форматирование ----------

def ellipsize(text: str, font: tkfont.Font, max_px: int) -> str:
    if font.measure(text) <= max_px:
        return text
    ell = "…"
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if font.measure(text[:mid] + ell) <= max_px:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + ell


def fmt_version(core_ver: int | None) -> str:
    if not core_ver:
        return ""
    major, minor = divmod(int(core_ver), 100)
    return f"v{major}.0" if minor == 0 else f"v{major}.{minor:02d}"


def fmt_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} Б"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} КБ".replace(".", ",")
    return f"{num_bytes / (1024 * 1024):.1f} МБ".replace(".", ",")


def fmt_elapsed(seconds: float) -> str:
    return f"{seconds:.1f} с".replace(".", ",")


def draw_round_rect(canvas: tk.Canvas, x0, y0, x1, y1, radius, fill, outline=None, width=1):
    r = max(0.0, min(float(radius), (x1 - x0) / 2.0, (y1 - y0) / 2.0))
    if outline:
        draw_round_rect(canvas, x0, y0, x1, y1, radius, outline)
        inset = max(1, int(width))
        draw_round_rect(canvas, x0 + inset, y0 + inset, x1 - inset, y1 - inset,
                        max(0.0, r - inset), fill)
        return
    if r <= 0:
        canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=fill)
        return
    canvas.create_rectangle(x0 + r, y0, x1 - r, y1, fill=fill, outline=fill)
    canvas.create_rectangle(x0, y0 + r, x1, y1 - r, fill=fill, outline=fill)
    canvas.create_oval(x0, y0, x0 + 2 * r, y0 + 2 * r, fill=fill, outline=fill)
    canvas.create_oval(x1 - 2 * r, y0, x1, y0 + 2 * r, fill=fill, outline=fill)
    canvas.create_oval(x0, y1 - 2 * r, x0 + 2 * r, y1, fill=fill, outline=fill)
    canvas.create_oval(x1 - 2 * r, y1 - 2 * r, x1, y1, fill=fill, outline=fill)


# ---------- собственные элементы интерфейса ----------

class ModernButton(tk.Button):
    KINDS = {
        "primary": {
            "bg": C["accent_bg"], "fg": "#ffffff", "border": C["accent_bg"],
            "hover_bg": C["accent_bg_hover"], "hover_fg": "#ffffff", "hover_border": C["accent_bg_hover"],
            "press_bg": C["accent_bg_press"], "press_fg": "#ffffff",
            "dis_bg": C["surface_2"], "dis_fg": C["disabled"], "dis_border": C["border"],
            "focus": C["focus"],
        },
        "secondary": {
            "bg": C["surface_2"], "fg": C["text"], "border": C["border_strong"],
            "hover_bg": C["surface_3"], "hover_fg": "#ffffff", "hover_border": "#4a4f5c",
            "press_bg": "#303540", "press_fg": "#ffffff",
            "dis_bg": C["surface"], "dis_fg": C["disabled"], "dis_border": C["border"],
            "focus": C["accent"],
        },
        "ghost": {
            "bg": None, "fg": C["muted"], "border": None,
            "hover_bg": C["surface_2"], "hover_fg": C["text"], "hover_border": None,
            "press_bg": C["surface_3"], "press_fg": C["text"],
            "dis_bg": None, "dis_fg": C["disabled"], "dis_border": None,
            "focus": C["accent"],
        },
        "link": {
            "bg": None, "fg": C["accent_light"], "border": None,
            "hover_bg": None, "hover_fg": C["accent_hover"], "hover_border": None,
            "press_bg": None, "press_fg": C["accent"],
            "dis_bg": None, "dis_fg": C["disabled"], "dis_border": None,
            "focus": C["accent"],
        },
    }

    def __init__(self, master, text="", command=None, kind="secondary", font_key="button",
                 padx=14, pady=8, **kw):
        self.kind = kind
        self._hover = False
        self._enabled = True
        try:
            self._parent_bg = master.cget("bg")
        except Exception:
            self._parent_bg = C["bg"]
        self._font = FONTS[font_key]
        super().__init__(
            master, text=text, command=command, font=self._font,
            relief="flat", bd=0, highlightthickness=1, takefocus=1,
            cursor="hand2", padx=padx, pady=pady, **kw
        )
        self._apply()
        self.bind("<Enter>", self._on_enter, add="+")
        self.bind("<Leave>", self._on_leave, add="+")
        self.bind("<FocusIn>", lambda _e: self._apply(), add="+")
        self.bind("<FocusOut>", lambda _e: self._apply(), add="+")

    def _spec(self):
        return self.KINDS[self.kind]

    def _parent_color(self):
        spec = self._spec()
        return spec["bg"] if spec["bg"] is not None else self._parent_bg

    def _apply(self):
        s = self._spec()
        pbg = self._parent_color()
        if not self._enabled:
            bg = s["dis_bg"] if s["dis_bg"] is not None else pbg
            fg = s["dis_fg"]
            border = s["dis_border"] if s["dis_border"] is not None else pbg
            press_bg = bg
            press_fg = fg
        elif self._hover:
            bg = s["hover_bg"] if s["hover_bg"] is not None else pbg
            fg = s["hover_fg"]
            border = s["hover_border"] if s["hover_border"] is not None else bg
            press_bg = s["press_bg"] if s["press_bg"] is not None else bg
            press_fg = s["press_fg"]
        else:
            bg = s["bg"] if s["bg"] is not None else pbg
            fg = s["fg"]
            border = s["border"] if s["border"] is not None else pbg
            press_bg = s["press_bg"] if s["press_bg"] is not None else bg
            press_fg = s["press_fg"]
        self.configure(
            bg=bg, fg=fg, activebackground=press_bg, activeforeground=press_fg,
            highlightbackground=border, highlightcolor=s["focus"],
            disabledforeground=s["dis_fg"],
        )

    def _on_enter(self, _event=None):
        if self._enabled:
            self._hover = True
            self._apply()

    def _on_leave(self, _event=None):
        self._hover = False
        self._apply()

    def set_text(self, text: str):
        self.configure(text=text)

    def set_enabled(self, enabled: bool):
        self._enabled = bool(enabled)
        self._hover = False
        self.configure(state="normal" if self._enabled else "disabled",
                       cursor="hand2" if self._enabled else "arrow")
        self._apply()


class Badge(tk.Canvas):
    def __init__(self, master, bg, text="CDR", image=None, width=42, height=36,
                 fill=None, fg=None, font_key="badge"):
        super().__init__(master, width=width, height=height, bg=bg,
                         highlightthickness=0, bd=0)
        self._bw, self._bh = width, height
        self._bg = bg
        self._text = text
        self._image = image
        self._fill = fill or C["accent_soft"]
        self._fg = fg or C["accent_light"]
        self._font_key = font_key
        self.redraw()

    def redraw(self, bg=None, fill=None, fg=None):
        if bg is not None:
            self._bg = bg
            self.configure(bg=bg)
        if fill is not None:
            self._fill = fill
        if fg is not None:
            self._fg = fg
        self.delete("all")
        draw_round_rect(self, 0, 0, self._bw, self._bh, min(8, self._bh / 2), self._fill)
        if self._image is not None:
            self.create_image(self._bw / 2, self._bh / 2, image=self._image)
        else:
            self.create_text(self._bw / 2, self._bh / 2, text=self._text,
                             font=FONTS[self._font_key], fill=self._fg)


class Chip(tk.Canvas):
    def __init__(self, master, bg, text="", fg=None, fill=None, font_key="chip", height=22, padx=8):
        super().__init__(master, height=height, width=1, bg=bg, highlightthickness=0, bd=0)
        self._bg = bg
        self._text = text
        self._fg = fg or C["accent_light"]
        self._fill = fill or C["accent_soft"]
        self._font_key = font_key
        self._height = height
        self._padx = padx
        self._font = FONTS[font_key]
        self._draw()

    def set(self, text: str | None = None, fg: str | None = None, fill: str | None = None,
            bg: str | None = None):
        if text is not None:
            self._text = text
        if fg is not None:
            self._fg = fg
        if fill is not None:
            self._fill = fill
        if bg is not None:
            self._bg = bg
            self.configure(bg=bg)
        self._draw()

    def _draw(self):
        self.delete("all")
        w = max(2 * self._padx + 4, self._font.measure(self._text) + 2 * self._padx)
        self.configure(width=w, height=self._height)
        draw_round_rect(self, 0, 0, w, self._height, self._height / 2, self._fill)
        self.create_text(w / 2, self._height / 2, text=self._text, font=self._font, fill=self._fg)


class VersionTile(tk.Frame):
    def __init__(self, master, value, command):
        super().__init__(master, bg=C["surface_2"], height=68,
                         highlightthickness=1, highlightbackground=C["border"],
                         highlightcolor=C["focus"], takefocus=1, cursor="hand2")
        self.value = value
        self.command = command
        self._selected = False
        self._hover = False
        self._enabled = True
        self._focused = False
        self.grid_propagate(False)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self.num_lbl = tk.Label(self, text=value, font=FONTS["tile_num"],
                                bg=C["surface_2"], fg=C["text"], cursor="hand2")
        self.num_lbl.grid(row=0, column=0, sticky="s", pady=(8, 0))
        self.sub_lbl = tk.Label(self, text="версия CDR", font=FONTS["tile_sub"],
                                bg=C["surface_2"], fg=C["muted"], cursor="hand2")
        self.sub_lbl.grid(row=1, column=0, sticky="n", pady=(0, 8))
        self.check_lbl = tk.Label(self, text="✓", font=FONTS["tile_check"],
                                  bg=C["surface_2"], fg=C["accent_light"], cursor="hand2")
        self.check_lbl.place(relx=1.0, x=-9, y=7, anchor="ne")
        self.check_lbl.place_forget()

        for w in (self, self.num_lbl, self.sub_lbl, self.check_lbl):
            w.bind("<Button-1>", self._on_click, add="+")
            w.bind("<Enter>", self._on_enter, add="+")
            w.bind("<Leave>", self._on_leave, add="+")
        self.bind("<Return>", self._on_key, add="+")
        self.bind("<space>", self._on_key, add="+")
        self.bind("<FocusIn>", self._on_focus_in, add="+")
        self.bind("<FocusOut>", self._on_focus_out, add="+")
        self._apply()

    def _apply(self):
        if not self._enabled:
            bg, border = C["surface"], C["border"]
            num_fg, sub_fg = C["disabled"], C["disabled"]
        elif self._selected:
            bg, border = C["accent_soft"], C["accent_soft_border"]
            num_fg, sub_fg = "#ffffff", C["accent_light"]
        elif self._hover:
            bg, border = C["surface_3"], C["border_strong"]
            num_fg, sub_fg = C["text"], C["muted"]
        else:
            bg, border = C["surface_2"], C["border"]
            num_fg, sub_fg = C["text"], C["muted"]

        if self._focused and self._enabled:
            border = C["focus"] if not self._selected else C["accent_soft_border"]
            if self._selected:
                border = "#b9d3ff"

        self.configure(bg=bg, highlightbackground=border, highlightcolor=C["focus"])
        self.num_lbl.configure(bg=bg, fg=num_fg)
        self.sub_lbl.configure(bg=bg, fg=sub_fg)
        self.check_lbl.configure(bg=bg, fg=C["accent_light"] if self._enabled else C["disabled"])
        if self._selected and self._enabled:
            self.check_lbl.place(relx=1.0, x=-9, y=7, anchor="ne")
            self.check_lbl.lift()
        else:
            self.check_lbl.place_forget()

    def set_selected(self, selected: bool):
        self._selected = bool(selected)
        self._apply()

    def set_enabled(self, enabled: bool):
        self._enabled = bool(enabled)
        self._hover = False
        self.configure(takefocus=1 if enabled else 0, cursor="hand2" if enabled else "arrow")
        for w in (self.num_lbl, self.sub_lbl, self.check_lbl):
            w.configure(cursor="hand2" if enabled else "arrow")
        self._apply()

    def _on_click(self, _event=None):
        if not self._enabled:
            return
        try:
            self.focus_set()
        except Exception:
            pass
        self.command(self.value)

    def _on_key(self, _event=None):
        if self._enabled:
            self.command(self.value)

    def _on_enter(self, _event=None):
        if self._enabled:
            self._hover = True
            self._apply()

    def _on_leave(self, _event=None):
        self._hover = False
        self._apply()

    def _on_focus_in(self, _event=None):
        self._focused = True
        self._apply()

    def _on_focus_out(self, _event=None):
        self._focused = False
        self._apply()


class ProgressBar(tk.Canvas):
    def __init__(self, master, bg, height=6):
        super().__init__(master, height=height, bg=bg, highlightthickness=0, bd=0)
        self._bg = bg
        self._value = 0.0
        self._color = C["accent"]
        self.bind("<Configure>", lambda _e: self._draw())

    def set(self, value: float, color: str | None = None):
        self._value = max(0.0, min(100.0, float(value)))
        if color is not None:
            self._color = color
        self._draw()

    def _draw(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w <= 1 or h <= 1:
            return
        self.delete("all")
        r = h / 2.0
        draw_round_rect(self, 0, 0, w, h, r, "#272b33")
        if self._value > 0:
            fill_w = w if self._value >= 100 else max(h, w * self._value / 100.0)
            draw_round_rect(self, 0, 0, min(w, fill_w), h, r, self._color)


class RecentRow(tk.Frame):
    def __init__(self, master, app, path: str, missing: bool):
        super().__init__(master, bg=C["sidebar"], takefocus=1, highlightthickness=1,
                         highlightbackground=C["sidebar"], highlightcolor=C["accent"], cursor="hand2")
        self.app = app
        self.path = path
        self.missing = missing
        self._hover = False
        self._focused = False
        self._enabled = True

        badge_fill = C["danger_soft"] if missing else C["surface_3"]
        badge_fg = C["danger"] if missing else C["accent_light"]
        self.badge = Badge(self, bg=C["sidebar"], text="CDR", width=36, height=28,
                           fill=badge_fill, fg=badge_fg)
        self.badge.pack(side="left", padx=(8, 9), pady=6)

        self.text_box = tk.Frame(self, bg=C["sidebar"], cursor="hand2")
        self.text_box.pack(side="left", fill="x", expand=True, pady=3)

        base = os.path.basename(path)
        name = ellipsize(base, FONTS["recent_name"], 180)
        if missing:
            name = ellipsize(base + "  · нет файла", FONTS["recent_name"], 190)
        self.name_lbl = tk.Label(
            self.text_box, text=name, font=FONTS["recent_name"], bg=C["sidebar"],
            fg=C["danger"] if missing else C["text"], anchor="w", cursor="hand2",
        )
        self.name_lbl.pack(fill="x")
        folder = os.path.dirname(path) or path
        self.path_lbl = tk.Label(
            self.text_box, text=ellipsize(folder, FONTS["recent_path"], 190),
            font=FONTS["recent_path"], bg=C["sidebar"], fg=C["muted"], anchor="w", cursor="hand2",
        )
        self.path_lbl.pack(fill="x", pady=(0, 0))

        for w in (self, self.badge, self.text_box, self.name_lbl, self.path_lbl):
            w.bind("<Button-1>", self._on_click, add="+")
            w.bind("<Enter>", self._on_enter, add="+")
            w.bind("<Leave>", self._on_leave, add="+")
        self.bind("<Return>", self._on_key, add="+")
        self.bind("<space>", self._on_key, add="+")
        self.bind("<FocusIn>", self._on_focus_in, add="+")
        self.bind("<FocusOut>", self._on_focus_out, add="+")
        self._apply()

    def _bg(self):
        if not self._enabled:
            return C["sidebar"]
        return C["surface_2"] if self._hover else C["sidebar"]

    def _apply(self):
        bg = self._bg()
        border = C["accent"] if (self._focused and self._enabled) else bg
        self.configure(bg=bg, highlightbackground=border, highlightcolor=C["accent"])
        self.text_box.configure(bg=bg)
        self.name_lbl.configure(bg=bg, fg=C["danger"] if self.missing else C["text"])
        self.path_lbl.configure(bg=bg)
        badge_fill = C["danger_soft"] if self.missing else (C["surface_2"] if self._hover else C["surface_3"])
        self.badge.redraw(bg=bg, fill=badge_fill)

    def set_enabled(self, enabled: bool):
        self._enabled = bool(enabled)
        self._hover = False
        self.configure(takefocus=1 if enabled else 0, cursor="hand2" if enabled else "arrow")
        self._apply()

    def _open(self):
        if self._enabled:
            self.app.root.after(0, lambda p=self.path: self.app._open_recent_path(p))

    def _on_click(self, _event=None):
        if not self._enabled:
            return
        try:
            self.focus_set()
        except Exception:
            pass
        self._open()

    def _on_key(self, _event=None):
        self._open()

    def _on_enter(self, _event=None):
        if self._enabled:
            self._hover = True
            self._apply()

    def _on_leave(self, _event=None):
        self._hover = False
        self._apply()

    def _on_focus_in(self, _event=None):
        self._focused = True
        self._apply()

    def _on_focus_out(self, _event=None):
        self._focused = False
        self._apply()


# ---------- приложение ----------

class CdrDowngradeApp:
    def __init__(self, root: tk.Tk):
        init_fonts()
        self.root = root
        self.settings = load_settings()
        self.converting = False
        self.auto_output = True
        self.last_output: str | None = None
        self.recent_shown: list[str] = []
        self.recent_rows: list[RecentRow] = []
        self.msg_queue: queue.Queue = queue.Queue()
        self.log_lines: list[str] = []
        self.journal_win: tk.Toplevel | None = None
        self.journal_text: tk.Text | None = None
        self._convert_start: float | None = None
        self._elapsed_job: str | None = None
        self._current_percent = 0

        self.source_var = tk.StringVar(value="")
        self.output_var = tk.StringVar(value="")
        self.version_var = tk.StringVar(value=self.settings["last_version"])
        self.status_var = tk.StringVar(value="Выберите исходный файл CDR.")
        self.stage_var = tk.StringVar(value="Готов к работе")
        self.percent_var = tk.StringVar(value="0%")
        self.elapsed_var = tk.StringVar(value="—")

        self._load_assets()
        self._configure_root()
        self._build_ui()
        self._sync_version_ui()
        self._refresh_recent()
        self._update_output_display()
        self._reset_idle_progress()
        self.root.after(80, self._poll_queue)

    # ---------- окно и ресурсы ----------

    def _load_assets(self):
        self._images = {}
        for key, name in (
            ("app", "app-40.png"),
            ("app64", "app-64.png"),
            ("folder", "folder-24.png"),
            ("folder20", "folder-20.png"),
            ("history", "history-56.png"),
        ):
            path = ASSETS_DIR / name
            if path.is_file():
                try:
                    self._images[key] = tk.PhotoImage(file=str(path))
                except Exception:
                    pass
        self.icon_app = self._images.get("app")
        self.icon_folder = self._images.get("folder")
        self.icon_history = self._images.get("history")

    def _configure_root(self):
        self.root.title("cdrDSave — понижение версии CorelDRAW")
        self.root.configure(bg=C["bg"])
        self.root.geometry("1000x760")
        self.root.minsize(980, 720)
        if ICON_PATH.is_file():
            try:
                self.root.iconbitmap(default=str(ICON_PATH))
            except Exception:
                pass
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

    def _label(self, parent, text="", font_key="body", fg=None, bg=None, **kw):
        return tk.Label(
            parent, text=text, font=FONTS[font_key], bg=bg or parent.cget("bg"),
            fg=fg or C["text"], **kw
        )

    # ---------- сборка интерфейса ----------

    def _build_ui(self):
        # Шапка
        header = tk.Frame(self.root, bg=C["bg"])
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(1, weight=1)

        if self.icon_app is not None:
            tk.Label(header, image=self.icon_app, bg=C["bg"], bd=0).grid(
                row=0, column=0, rowspan=2, padx=(26, 14), pady=(18, 16), sticky="w"
            )
        else:
            tk.Label(header, text="↓", font=FONTS["title"], fg=C["accent"],
                     bg=C["bg"]).grid(row=0, column=0, rowspan=2, padx=(26, 14), pady=(18, 16))

        tk.Label(header, text="cdrDSave", font=FONTS["title"], bg=C["bg"],
                 fg=C["text"], anchor="w").grid(row=0, column=1, sticky="sw", pady=(16, 0))
        tk.Label(
            header, text="Локальное пересохранение макетов CorelDRAW в старые версии CDR",
            font=FONTS["subtitle"], bg=C["bg"], fg=C["muted"], anchor="w",
        ).grid(row=1, column=1, sticky="nw", pady=(1, 0))

        tk.Frame(self.root, bg=C["border"], height=1).grid(row=0, column=0, sticky="sew")

        # Тело: слева рабочая область, справа история
        body = tk.Frame(self.root, bg=C["bg"])
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1, minsize=640)
        body.columnconfigure(1, minsize=1)
        body.columnconfigure(2, minsize=320)
        body.rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=C["bg"])
        left.grid(row=0, column=0, sticky="nsew")

        divider = tk.Frame(body, bg=C["border"], width=1)
        divider.grid(row=0, column=1, sticky="ns")

        self._build_sidebar(body)

        # 1. Исходный файл
        row = tk.Frame(left, bg=C["bg"])
        row.pack(fill="x", padx=26, pady=(20, 0))
        self._label(row, "ИСХОДНЫЙ ФАЙЛ", "section", C["muted"]).pack(side="left")

        src_card = tk.Frame(left, bg=C["surface"], highlightthickness=1,
                            highlightbackground=C["border"], highlightcolor=C["border"])
        src_card.pack(fill="x", padx=26, pady=(6, 0))
        src_card.columnconfigure(1, weight=1)

        self.source_badge = Badge(
            src_card, bg=C["surface"], text="CDR", width=42, height=36,
            fill=C["accent_soft"], fg=C["accent_light"],
        )
        self.source_badge.grid(row=0, column=0, rowspan=2, padx=(14, 12), pady=13)
        self.source_name_lbl = self._label(
            src_card, "Файл не выбран", "card_title", C["text"], bg=C["surface"], anchor="w"
        )
        self.source_name_lbl.grid(row=0, column=1, sticky="sw", pady=(11, 0))
        self.source_sub_lbl = self._label(
            src_card, "Выберите .cdr, чтобы пересохранить его в старую версию",
            "card_sub", C["muted"], bg=C["surface"], anchor="w",
        )
        self.source_sub_lbl.grid(row=1, column=1, sticky="nw", pady=(1, 11))

        self.source_chip = Chip(src_card, bg=C["surface"], text="", height=22, padx=8)
        self.source_chip.grid(row=0, column=2, rowspan=2, padx=(8, 4))
        self.source_chip.grid_remove()

        self.source_btn = ModernButton(
            src_card, text="Выбрать…", command=self._browse_source, kind="secondary",
            font_key="button_small", padx=12, pady=7,
        )
        self.source_btn.grid(row=0, column=3, rowspan=2, padx=(8, 14), pady=12)

        self.source_info = self._label(
            left, "", "hint", C["muted"], bg=C["bg"], anchor="w", justify="left", wraplength=590
        )
        self.source_info.pack(fill="x", padx=26, pady=(6, 0))

        # 2. Куда сохранить
        out_head = tk.Frame(left, bg=C["bg"])
        out_head.pack(fill="x", padx=26, pady=(14, 0))
        out_head.columnconfigure(0, weight=1)
        self._label(out_head, "КУДА СОХРАНИТЬ", "section", C["muted"]).grid(
            row=0, column=0, sticky="w"
        )
        self.output_auto_btn = ModernButton(
            out_head, text="Рядом с исходником", command=self._use_auto_output,
            kind="link", font_key="link", padx=4, pady=2,
        )
        self.output_auto_btn.grid(row=0, column=1, sticky="e", padx=(8, 0))

        out_card = tk.Frame(left, bg=C["surface"], highlightthickness=1,
                            highlightbackground=C["border"], highlightcolor=C["border"])
        out_card.pack(fill="x", padx=26, pady=(6, 0))
        out_card.columnconfigure(1, weight=1)

        self.output_badge = Badge(
            out_card, bg=C["surface"], image=self.icon_folder, width=42, height=36,
            fill=C["accent_soft"],
        )
        self.output_badge.grid(row=0, column=0, rowspan=2, padx=(14, 12), pady=13)
        self.output_name_lbl = self._label(
            out_card, "Куда сохранить", "card_title", C["text"], bg=C["surface"], anchor="w"
        )
        self.output_name_lbl.grid(row=0, column=1, sticky="sw", pady=(11, 0))
        self.output_sub_lbl = self._label(
            out_card, "Путь появится после выбора исходного файла", "card_sub",
            C["muted"], bg=C["surface"], anchor="w",
        )
        self.output_sub_lbl.grid(row=1, column=1, sticky="nw", pady=(1, 11))

        self.output_browse_btn = ModernButton(
            out_card, text="Обзор…", command=self._browse_output, kind="secondary",
            font_key="button_small", padx=12, pady=7,
        )
        self.output_browse_btn.grid(row=0, column=2, rowspan=2, padx=(8, 14), pady=12)

        # 3. Версия
        ver_head = tk.Frame(left, bg=C["bg"])
        ver_head.pack(fill="x", padx=26, pady=(14, 0))
        ver_head.columnconfigure(0, weight=1)
        self._label(ver_head, "ВЕРСИЯ ДЛЯ СОХРАНЕНИЯ", "section", C["muted"]).grid(
            row=0, column=0, sticky="w"
        )
        self.other_ver_btn = ModernButton(
            ver_head, text="Другая версия ▾", command=self._open_version_menu,
            kind="link", font_key="link", padx=4, pady=2,
        )
        self.other_ver_btn.grid(row=0, column=1, sticky="e", padx=(8, 0))

        tiles = tk.Frame(left, bg=C["bg"])
        tiles.pack(fill="x", padx=26, pady=(6, 0))
        self.version_tiles: dict[str, VersionTile] = {}
        for i, ver in enumerate(PRESET_VERSIONS):
            tiles.columnconfigure(i, weight=1, uniform="tiles")
            tile = VersionTile(tiles, ver, self._select_version)
            tile.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 10, 0))
            self.version_tiles[ver] = tile

        self.version_hint = self._label(
            left,
            "Проверено на этом ПК: 24, 19 и 16. Чем старше версия, тем выше риск, "
            "что новые эффекты v27+ не сохранятся — проверяйте результат.",
            "hint", C["muted"], bg=C["bg"], anchor="w", justify="left", wraplength=590,
        )
        self.version_hint.pack(fill="x", padx=26, pady=(8, 0))

        # Действия
        actions = tk.Frame(left, bg=C["bg"])
        actions.pack(fill="x", padx=26, pady=(16, 0))
        self.convert_btn = ModernButton(
            actions, text="Пересохранить в CDR 24", command=self._start_convert,
            kind="primary", font_key="button", padx=18, pady=10,
        )
        self.convert_btn.pack(side="left")
        self.folder_btn = ModernButton(
            actions, text="Показать в папке", command=self._show_in_folder,
            kind="secondary", font_key="button_small", padx=12, pady=9,
        )
        self.folder_btn.pack(side="left", padx=(10, 0))
        self.folder_btn.set_enabled(False)

        # Прогресс
        progress_card = tk.Frame(left, bg=C["surface"], highlightthickness=1,
                                 highlightbackground=C["border"])
        progress_card.pack(fill="x", padx=26, pady=(14, 0))
        inner = tk.Frame(progress_card, bg=C["surface"])
        inner.pack(fill="x", padx=14, pady=(11, 12))
        inner.columnconfigure(0, weight=1)

        top = tk.Frame(inner, bg=C["surface"])
        top.grid(row=0, column=0, sticky="ew")
        top.columnconfigure(0, weight=1)
        self.stage_lbl = self._label(top, "", "body_bold", C["text"], bg=C["surface"], anchor="w")
        self.stage_lbl.configure(textvariable=self.stage_var)
        self.stage_lbl.grid(row=0, column=0, sticky="w")
        self.elapsed_lbl = self._label(
            top, "", "elapsed", C["muted"], bg=C["surface"], anchor="e"
        )
        self.elapsed_lbl.configure(textvariable=self.elapsed_var)
        self.elapsed_lbl.grid(row=0, column=1, sticky="e", padx=(0, 10))
        self.percent_lbl = self._label(
            top, "", "percent", C["text"], bg=C["surface"], anchor="e"
        )
        self.percent_lbl.configure(textvariable=self.percent_var)
        self.percent_lbl.grid(row=0, column=2, sticky="e")

        self.progress_bar = ProgressBar(inner, bg=C["surface"], height=6)
        self.progress_bar.grid(row=1, column=0, sticky="ew", pady=(9, 0))

        status_row = tk.Frame(inner, bg=C["surface"])
        status_row.grid(row=2, column=0, sticky="ew", pady=(9, 0))
        status_row.columnconfigure(1, weight=1)
        self.status_dot = tk.Canvas(status_row, width=8, height=8, bg=C["surface"],
                                    highlightthickness=0, bd=0)
        self.status_dot.grid(row=0, column=0, padx=(0, 7), sticky="w")
        self.status_lbl = self._label(
            status_row, "", "hint", C["muted"], bg=C["surface"], anchor="w",
            justify="left", wraplength=560,
        )
        self.status_lbl.configure(textvariable=self.status_var)
        self.status_lbl.grid(row=0, column=1, sticky="w")

        # Нижняя строка
        foot = tk.Frame(left, bg=C["bg"])
        foot.pack(fill="x", padx=26, pady=(9, 0))
        self.journal_btn = ModernButton(
            foot, text="Журнал", command=self._open_journal, kind="ghost",
            font_key="button_small", padx=6, pady=2,
        )
        self.journal_btn.pack(side="left")
        self.update_btn = ModernButton(
            foot, text="Обновления", command=self._open_updater, kind="ghost",
            font_key="button_small", padx=6, pady=2,
        )
        self.update_btn.pack(side="left", padx=(3, 0))
        self._label(
            foot, "Оригинал не изменяется · файл проверяется после сохранения",
            "hint", C["subtle"], bg=C["bg"],
        ).pack(side="right")

    def _build_sidebar(self, body):
        sidebar = tk.Frame(body, bg=C["sidebar"])
        sidebar.grid(row=0, column=2, sticky="nsew")
        sidebar.columnconfigure(0, weight=1)
        sidebar.rowconfigure(1, weight=1)

        head = tk.Frame(sidebar, bg=C["sidebar"])
        head.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 0))
        head.columnconfigure(0, weight=1)
        self._label(
            head, "Последние файлы", "sidebar_title", C["text"], bg=C["sidebar"]
        ).grid(row=0, column=0, sticky="w")
        self.recent_count_lbl = self._label(
            head, "0 / 10", "hint", C["subtle"], bg=C["sidebar"]
        )
        self.recent_count_lbl.grid(row=0, column=1, sticky="e")
        self._label(
            head, "Нажмите на файл, чтобы открыть его снова", "hint",
            C["muted"], bg=C["sidebar"],
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(3, 0))

        self.recent_container = tk.Frame(sidebar, bg=C["sidebar"])
        self.recent_container.grid(row=1, column=0, sticky="nsew")
        self.recent_container.columnconfigure(0, weight=1)
        self.recent_container.rowconfigure(0, weight=1)

        self.recent_list = tk.Frame(self.recent_container, bg=C["sidebar"])
        self.recent_list.grid(row=0, column=0, sticky="new", padx=10, pady=(8, 0))

        self.recent_empty = tk.Frame(self.recent_container, bg=C["sidebar"])
        self.recent_empty.grid(row=0, column=0, sticky="nsew")
        empty_inner = tk.Frame(self.recent_empty, bg=C["sidebar"])
        empty_inner.place(relx=0.5, rely=0.42, anchor="center")
        if self.icon_history is not None:
            tk.Label(empty_inner, image=self.icon_history, bg=C["sidebar"], bd=0).pack()
        self._label(
            empty_inner, "Пока ничего нет", "body_bold", C["text_2"], bg=C["sidebar"]
        ).pack(pady=(10, 3))
        self._label(
            empty_inner, "Здесь появятся последние 10\nоткрытых файлов CDR",
            "hint", C["muted"], bg=C["sidebar"], justify="center",
        ).pack()

        foot = tk.Frame(sidebar, bg=C["sidebar"])
        foot.grid(row=2, column=0, sticky="sew", padx=16, pady=(6, 14))
        foot.columnconfigure(0, weight=1)
        self.clear_recent_btn = ModernButton(
            foot, text="Очистить историю", command=self._clear_recent, kind="ghost",
            font_key="button_small", padx=8, pady=5,
        )
        self.clear_recent_btn.grid(row=0, column=0, sticky="w")
        self._label(
            foot, "Только на этом ПК", "hint", C["subtle"], bg=C["sidebar"]
        ).grid(row=0, column=1, sticky="e")

    # ---------- статус, прогресс ----------

    def _set_status(self, text: str, kind: str = "neutral"):
        self.status_var.set(text)
        palette = {
            "neutral": (C["subtle"], C["muted"]),
            "active": (C["accent"], C["text_2"]),
            "success": (C["success"], C["success"]),
            "error": (C["danger"], C["danger"]),
        }
        dot, fg = palette.get(kind, palette["neutral"])
        self.status_dot.delete("all")
        self.status_dot.create_oval(1, 1, 7, 7, fill=dot, outline=dot)
        self.status_lbl.configure(fg=fg)

    def _set_progress_ui(self, pct: int, text: str, color: str | None = None):
        pct = max(0, min(100, int(pct)))
        self._current_percent = pct
        self.percent_var.set(f"{pct}%")
        self.stage_var.set(text)
        self.progress_bar.set(pct, color or C["accent"])

    def _reset_idle_progress(self):
        self._stop_elapsed()
        self._convert_start = None
        self._set_progress_ui(0, "Готов к работе", C["accent"])
        self.elapsed_var.set("—")
        self._set_status("Выберите исходный файл CDR.", "neutral")

    def _reset_ready_state(self):
        self.last_output = None
        if not self.converting:
            self.folder_btn.set_enabled(False)
            self._stop_elapsed()
            self._convert_start = None
            self._set_progress_ui(0, "Готов к пересохранению", C["accent"])
            self.elapsed_var.set("—")
            if self.source_var.get():
                self._set_status(
                    "Файл выбран. Проверьте версию и нажмите «Пересохранить».", "neutral"
                )

    def _start_elapsed(self):
        self._stop_elapsed()
        self._convert_start = time.monotonic()
        self.elapsed_var.set(fmt_elapsed(0.0))
        self._tick_elapsed()

    def _tick_elapsed(self):
        if not self.converting or self._convert_start is None:
            return
        self.elapsed_var.set(fmt_elapsed(time.monotonic() - self._convert_start))
        try:
            self._elapsed_job = self.root.after(100, self._tick_elapsed)
        except tk.TclError:
            self._elapsed_job = None

    def _stop_elapsed(self):
        if self._elapsed_job is not None:
            try:
                self.root.after_cancel(self._elapsed_job)
            except Exception:
                pass
            self._elapsed_job = None

    # ---------- журнал ----------

    def _clear_log(self):
        self.log_lines.clear()
        self._refresh_journal()

    def _append_log(self, msg: str):
        text = str(msg).rstrip()
        if not text:
            return
        self.log_lines.append(text)
        self._refresh_journal()

    def _refresh_journal(self):
        if self.journal_win is None or self.journal_text is None:
            return
        try:
            if not self.journal_win.winfo_exists():
                self.journal_win = None
                self.journal_text = None
                return
            self.journal_text.configure(state="normal")
            self.journal_text.delete("1.0", "end")
            self.journal_text.insert(
                "1.0", "\n".join(self.log_lines) if self.log_lines else "Записей пока нет."
            )
            self.journal_text.see("end")
            self.journal_text.configure(state="disabled")
        except tk.TclError:
            self.journal_win = None
            self.journal_text = None

    def _open_journal(self):
        if self.journal_win is not None:
            try:
                if self.journal_win.winfo_exists():
                    self.journal_win.deiconify()
                    self.journal_win.lift()
                    self.journal_win.focus_set()
                    return
            except tk.TclError:
                pass
            self.journal_win = None
            self.journal_text = None

        win = tk.Toplevel(self.root)
        win.title("Журнал — cdrDSave")
        win.configure(bg=C["bg"])
        win.geometry("680x400")
        win.minsize(520, 300)
        win.transient(self.root)
        self.journal_win = win

        outer = tk.Frame(win, bg=C["bg"])
        outer.pack(fill="both", expand=True, padx=18, pady=16)
        tk.Label(outer, text="Журнал пересохранения", font=FONTS["sidebar_title"],
                 bg=C["bg"], fg=C["text"], anchor="w").pack(fill="x")
        tk.Label(outer, text="Технические шаги без содержимого макета.",
                 font=FONTS["hint"], bg=C["bg"], fg=C["muted"], anchor="w").pack(
            fill="x", pady=(2, 10)
        )
        box = tk.Frame(outer, bg=C["surface"], highlightthickness=1,
                       highlightbackground=C["border"])
        box.pack(fill="both", expand=True)
        box.columnconfigure(0, weight=1)
        box.rowconfigure(0, weight=1)
        txt = tk.Text(
            box, bg=C["surface"], fg=C["text_2"], insertbackground=C["text"],
            relief="flat", bd=0, highlightthickness=0, font=FONTS["log"],
            wrap="word", padx=12, pady=10, selectbackground=C["accent_soft"],
            selectforeground="#ffffff",
        )
        txt.grid(row=0, column=0, sticky="nsew")
        sb = tk.Scrollbar(
            box, orient="vertical", command=txt.yview, bg=C["surface"],
            troughcolor=C["bg"], activebackground=C["border_strong"],
            bd=0, highlightthickness=0, relief="flat", width=12,
        )
        sb.grid(row=0, column=1, sticky="ns")
        txt.configure(yscrollcommand=sb.set)
        txt.insert("1.0", "\n".join(self.log_lines) if self.log_lines else "Записей пока нет.")
        txt.configure(state="disabled")
        self.journal_text = txt

        btn_row = tk.Frame(outer, bg=C["bg"])
        btn_row.pack(fill="x", pady=(12, 0))
        ModernButton(btn_row, text="Закрыть", command=win.destroy, kind="secondary",
                     font_key="button_small", padx=14, pady=7).pack(side="right")
        win.bind("<Escape>", lambda _e: win.destroy())

    # ---------- последние файлы ----------

    def _add_recent(self, path: str):
        ap = os.path.abspath(path)
        key = os.path.normcase(ap)
        recent = [
            p for p in self.settings.get("recent", [])
            if os.path.normcase(os.path.abspath(p)) != key
        ]
        recent.insert(0, ap)
        self.settings["recent"] = recent[:RECENT_LIMIT]
        save_settings(self.settings)
        self._refresh_recent()

    def _refresh_recent(self):
        recent = list(self.settings.get("recent", [])[:RECENT_LIMIT])
        self.recent_shown = recent
        self.recent_count_lbl.configure(text=f"{len(recent)} / {RECENT_LIMIT}")

        for child in self.recent_list.winfo_children():
            child.destroy()
        self.recent_rows = []

        if not recent:
            self.recent_empty.grid()
            self.recent_empty.tkraise()
            self.clear_recent_btn.set_enabled(False)
            return

        self.recent_empty.grid_remove()
        for path in recent:
            row = RecentRow(self.recent_list, self, path, missing=not os.path.isfile(path))
            row.pack(fill="x")
            if self.converting:
                row.set_enabled(False)
            self.recent_rows.append(row)
        self.clear_recent_btn.set_enabled(not self.converting)

    def _open_recent_path(self, path: str):
        if self.converting:
            return
        if not os.path.isfile(path):
            messagebox.showwarning("Файл не найден", f"Файл не найден:\n{path}", parent=self.root)
            return
        self._set_source(path)

    def _clear_recent(self):
        if self.converting or not self.settings.get("recent"):
            return
        if not messagebox.askyesno(
            "Очистить историю",
            "Удалить список последних открытых файлов?\nСами файлы останутся на месте.",
            parent=self.root,
        ):
            return
        self.settings["recent"] = []
        save_settings(self.settings)
        self._refresh_recent()

    # ---------- выбор файла и версии ----------

    def _browse_source(self):
        if self.converting:
            return
        src = self.source_var.get().strip()
        if src and os.path.isdir(os.path.dirname(src)):
            initialdir = os.path.dirname(src)
        else:
            initialdir = self.settings.get("last_dir") or os.path.expanduser("~")
            if not os.path.isdir(initialdir):
                initialdir = os.path.expanduser("~")
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Выберите исходный CDR",
            initialdir=initialdir,
            filetypes=[("CorelDRAW CDR", "*.cdr"), ("Все файлы", "*.*")],
        )
        if path:
            self._set_source(path)

    def _set_source(self, path: str):
        path = os.path.abspath(path)
        if not os.path.isfile(path):
            messagebox.showwarning("Файл не найден", f"Файл не найден:\n{path}", parent=self.root)
            return

        self.source_var.set(path)
        self.last_output = None
        self.folder_btn.set_enabled(False)
        self._clear_log()

        ver = engine.detect_source_version(path)
        name = os.path.basename(path)
        try:
            size_text = fmt_size(os.path.getsize(path))
        except OSError:
            size_text = ""
        folder = os.path.dirname(path)
        self.source_name_lbl.configure(text=ellipsize(name, FONTS["card_title"], 325))
        sub = f"{folder}  ·  {size_text}" if size_text else folder
        self.source_sub_lbl.configure(text=ellipsize(sub, FONTS["card_sub"], 345))
        self.source_btn.set_text("Заменить")

        if ver:
            self.source_chip.set(text=fmt_version(ver))
            self.source_chip.grid()
            if ver > engine.VIA_CORE:
                info = (
                    f"Версия {fmt_version(ver)} новее установленной CorelDRAW 25 — для открытия "
                    "будет создана временная копия с версией 25.0. Оригинал не изменяется."
                )
            else:
                info = (
                    f"Версия {fmt_version(ver)} — подмена версии не нужна, "
                    "файл откроется в CorelDRAW 25 напрямую."
                )
        else:
            self.source_chip.grid_remove()
            info = "Версия формата не определена — попробуем открыть файл в CorelDRAW 25 напрямую."
        self.source_info.configure(text=info)

        self.settings["last_dir"] = folder
        save_settings(self.settings)
        self._add_recent(path)
        self._update_auto_output()
        self._reset_ready_state()

    def _select_version(self, ver: str):
        if self.converting or str(ver) not in VERSIONS:
            return
        self.version_var.set(str(ver))
        self._on_version_change()

    def _on_version_change(self, _event=None):
        ver = self.version_var.get()
        if str(ver) not in VERSIONS:
            ver = "24"
            self.version_var.set(ver)
        self.settings["last_version"] = ver
        save_settings(self.settings)
        self._sync_version_ui()
        self._update_auto_output()
        if not self.converting:
            self._reset_ready_state()

    def _sync_version_ui(self):
        ver = self.version_var.get()
        for value, tile in self.version_tiles.items():
            tile.set_selected(value == ver)
        if ver in self.version_tiles:
            self.other_ver_btn.set_text("Другая версия ▾")
        else:
            self.other_ver_btn.set_text(f"Выбрано: CDR {ver} ▾")
        if not self.converting:
            self.convert_btn.set_text(f"Пересохранить в CDR {ver}")

    def _open_version_menu(self):
        if self.converting:
            return
        menu = tk.Menu(
            self.root, tearoff=0, bg=C["surface_2"], fg=C["text"],
            activebackground=C["accent_soft"], activeforeground="#ffffff",
            disabledforeground=C["disabled"], bd=0, relief="flat",
            activeborderwidth=0, selectcolor=C["accent_light"], font=FONTS["body"],
        )
        for ver in OTHER_VERSIONS:
            menu.add_radiobutton(
                label=f"CDR {ver}",
                variable=self.version_var,
                value=ver,
                command=self._on_version_change,
            )
        x = self.other_ver_btn.winfo_rootx()
        y = self.other_ver_btn.winfo_rooty() + self.other_ver_btn.winfo_height() + 4
        try:
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    # ---------- путь сохранения ----------

    def _update_auto_output(self):
        if not self.auto_output:
            self._update_output_display()
            return
        src = self.source_var.get().strip()
        ver = self.version_var.get().strip()
        if src and ver:
            stem = os.path.splitext(src)[0]
            self.output_var.set(f"{stem}_v{ver}.cdr")
        else:
            self.output_var.set("")
        self._update_output_display()

    def _set_custom_output(self, path: str):
        self.auto_output = False
        self.output_var.set(os.path.normpath(os.path.abspath(path)))
        self._update_output_display()

    def _use_auto_output(self):
        if self.converting or self.auto_output:
            return
        self.auto_output = True
        self._update_auto_output()
        if self.source_var.get():
            self._reset_ready_state()

    def _browse_output(self):
        if self.converting:
            return
        cur = self.output_var.get().strip()
        if cur and os.path.isdir(os.path.dirname(cur)):
            initialdir = os.path.dirname(cur)
            initialfile = os.path.basename(cur)
        else:
            src = self.source_var.get().strip()
            ver = self.version_var.get().strip()
            initialdir = os.path.dirname(src) if src else (self.settings.get("last_dir") or os.path.expanduser("~"))
            if not os.path.isdir(initialdir):
                initialdir = os.path.expanduser("~")
            initialfile = (os.path.splitext(os.path.basename(src))[0] + f"_v{ver}.cdr") if src else "output.cdr"
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Куда сохранить CDR",
            initialdir=initialdir,
            initialfile=initialfile,
            defaultextension=".cdr",
            filetypes=[("CorelDRAW CDR", "*.cdr"), ("Все файлы", "*.*")],
        )
        if not path:
            return
        self._set_custom_output(path)
        if self.source_var.get():
            self._reset_ready_state()

    def _update_output_display(self):
        src = self.source_var.get().strip()
        out = self.output_var.get().strip()
        if not src:
            self.output_name_lbl.configure(text="Куда сохранить")
            self.output_sub_lbl.configure(text="Путь появится после выбора исходного файла")
            try:
                self.output_name_lbl.configure(fg=C["text_2"])
            except Exception:
                pass
            if self.auto_output:
                self.output_auto_btn.set_text("Рядом с исходником")
            else:
                self.output_auto_btn.set_text("Рядом с исходником")
            self.output_auto_btn.set_enabled(False)
            return

        if not out:
            self.output_name_lbl.configure(text="Куда сохранить")
            self.output_sub_lbl.configure(text="Выберите место сохранения")
            self.output_auto_btn.set_text("Рядом с исходником")
            self.output_auto_btn.set_enabled(True)
            return

        name = os.path.basename(out)
        folder = os.path.dirname(out)
        self.output_name_lbl.configure(text=ellipsize(name, FONTS["card_title"], 330))
        self.output_sub_lbl.configure(text=ellipsize(folder, FONTS["card_sub"], 345))
        if self.auto_output:
            self.output_auto_btn.set_text("✓ Рядом с исходником")
        else:
            self.output_auto_btn.set_text("Рядом с исходником")
        self.output_auto_btn.set_enabled(True)

    # ---------- выполнение ----------

    def _set_busy(self, busy: bool):
        self.converting = busy
        ver = self.version_var.get()
        self.convert_btn.set_enabled(not busy)
        self.convert_btn.set_text("Пересохраняю…" if busy else f"Пересохранить в CDR {ver}")
        self.source_btn.set_enabled(not busy)
        self.output_browse_btn.set_enabled(not busy)
        self.other_ver_btn.set_enabled(not busy)
        for tile in self.version_tiles.values():
            tile.set_enabled(not busy)
        for row in self.recent_rows:
            row.set_enabled(not busy)
        self.clear_recent_btn.set_enabled((not busy) and bool(self.settings.get("recent")))
        self.output_auto_btn.set_enabled(not busy and bool(self.source_var.get()))
        if busy:
            self.folder_btn.set_enabled(False)
        else:
            self.folder_btn.set_enabled(bool(self.last_output and os.path.isfile(self.last_output)))

    def _start_convert(self):
        if self.converting:
            return
        src = self.source_var.get().strip()
        if not src or not os.path.isfile(src):
            messagebox.showwarning("Нет исходного файла", "Сначала выберите исходный файл CDR.", parent=self.root)
            return
        ver = self.version_var.get().strip()
        if ver not in VERSIONS:
            messagebox.showwarning("Версия не выбрана", "Выберите версию для сохранения.", parent=self.root)
            return
        out = self.output_var.get().strip()
        if not out:
            messagebox.showwarning("Не выбрано место сохранения", "Укажите, куда сохранить результат.", parent=self.root)
            return
        out = os.path.abspath(out)
        if os.path.normcase(out) == os.path.normcase(os.path.abspath(src)):
            messagebox.showerror("Неверный путь", "Выходной файл совпадает с исходным. Выберите другое имя.", parent=self.root)
            return

        force = False
        if os.path.exists(out):
            if not messagebox.askyesno(
                "Файл уже существует",
                f"Файл уже есть:\n{out}\n\nПерезаписать его?",
                parent=self.root,
            ):
                return
            force = True

        self.settings["last_dir"] = os.path.dirname(src)
        self.settings["last_version"] = ver
        save_settings(self.settings)

        while not self.msg_queue.empty():
            try:
                self.msg_queue.get_nowait()
            except queue.Empty:
                break

        self._clear_log()
        self._append_log(f"Исходный файл: {src}")
        self._append_log(f"Целевая версия: {ver}")
        self._append_log(f"Куда сохранить: {out}")

        self.last_output = None
        self._set_busy(True)
        self._current_percent = 0
        self._set_progress_ui(0, "Подготовка", C["accent"])
        self._set_status("Идёт пересохранение…", "active")
        self._start_elapsed()

        t = threading.Thread(target=self._worker, args=(src, ver, out, force), daemon=True)
        t.start()

    def _worker(self, src: str, ver: str, out: str, force: bool):
        def log_cb(msg: str):
            self.msg_queue.put(("log", str(msg)))

        def progress_cb(pct: int, text: str):
            self.msg_queue.put(("progress", (int(pct), str(text))))

        try:
            info = engine.convert_file(
                src, int(ver), out, force=force, log=log_cb, progress=progress_cb
            )
        except Exception as e:
            self.msg_queue.put(("done", (None, str(e))))
        else:
            self.msg_queue.put(("done", (info, None)))

    def _poll_queue(self):
        try:
            while True:
                kind, payload = self.msg_queue.get_nowait()
                if kind == "log":
                    self._append_log(payload)
                elif kind == "progress":
                    pct, text = payload
                    if self.converting and pct >= self._current_percent:
                        self._set_progress_ui(pct, text, C["accent"])
                elif kind == "done":
                    info, err = payload
                    self._convert_done(info, err)
        except queue.Empty:
            pass
        try:
            self.root.after(80, self._poll_queue)
        except tk.TclError:
            pass

    def _convert_done(self, info, err):
        elapsed = 0.0
        if self._convert_start is not None:
            elapsed = max(0.0, time.monotonic() - self._convert_start)
        self._stop_elapsed()
        self._convert_start = None

        if err:
            self._set_busy(False)
            self.elapsed_var.set(fmt_elapsed(elapsed))
            self.stage_var.set("Ошибка сохранения")
            self.progress_bar.set(self._current_percent, C["danger"])
            self._set_status("Не удалось пересохранить файл.", "error")
            self._append_log("Ошибка: " + err)
            messagebox.showerror("Не удалось пересохранить", err, parent=self.root)
            return

        self.last_output = info["out"]
        self._set_busy(False)
        self.elapsed_var.set(fmt_elapsed(elapsed))
        self._set_progress_ui(100, "Готово", C["success_bar"])
        res = info.get("res", {})
        if info.get("spoofed"):
            status_text = "Файл сохранён и проверен. Версия подменялась для открытия — проверьте макет."
        else:
            status_text = "Файл сохранён и проверен в CorelDRAW 25."
        self._set_status(status_text, "success")
        self._append_log(f"Готово: {info['out']}")
        self._append_log(
            f"  версия: {info['version']} | размер: {info['size']} байт | "
            f"страниц: {res.get('out_pages', '?')} | объектов на 1-й странице: {res.get('out_shapes', '?')}"
        )
        self._append_log("  Проверка: файл успешно открыт в CorelDRAW 25 после сохранения.")
        if info.get("spoofed"):
            self._append_log(
                "  Внимание: версия подменялась для открытия — проверьте внешний вид и текст результата."
            )

    def _open_updater(self):
        updater = ROOT_DIR / "src" / "cdrdsave_update.py"
        if not updater.is_file():
            messagebox.showerror(
                "Обновления недоступны",
                f"Не найден модуль обновлений:\n{updater}",
                parent=self.root,
            )
            return
        try:
            subprocess.Popen([sys.executable, str(updater), "--gui"], cwd=str(ROOT_DIR))
        except Exception as e:
            messagebox.showerror("Не удалось открыть обновления", str(e), parent=self.root)

    def _show_in_folder(self):
        if not self.last_output or not os.path.isfile(self.last_output):
            return
        try:
            subprocess.Popen(["explorer", "/select,", os.path.normpath(self.last_output)])
        except Exception as e:
            messagebox.showerror("Не удалось открыть папку", str(e), parent=self.root)

    def _on_close(self):
        if self.converting:
            if not messagebox.askyesno(
                "Идёт сохранение",
                "Пересохранение ещё выполняется. Всё равно закрыть окно?",
                parent=self.root,
            ):
                return
        save_settings(self.settings)
        self.root.destroy()


def main():
    _set_app_user_model_id()
    if os.name == "nt":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass
    root = tk.Tk()
    app = CdrDowngradeApp(root)
    root.protocol("WM_DELETE_WINDOW", app._on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
