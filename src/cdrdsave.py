#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cdrDSave — локальное пересохранение CDR 27+ в более старую версию через установленный CorelDRAW 2024 (v25).

Как это работает:
  1. Копирует CDR во временный файл и подменяет в копии только версию формата
     (fver/vrsn в content/root.dat + CorelVersion в META-INF/metadata.xml) на 25.0.
     Оригинал не изменяется.
  2. Открывает копию в локальном CorelDRAW 2024 (v25, COM) и сохраняет штатным
     Save As в нужную старую версию (например 24, 19 или 16).
  3. Проверяет, что результат открывается в CorelDRAW.

Важно: подмена версии обходит проверку версии, а не конвертирует новые возможности
формата. Работает, только если содержимое документа понятно CorelDRAW 25.
Сложные файлы с новыми эффектами/объектами v27+ могут не открыться или потерять
часть оформления — проверяйте результат. Для гарантированной совместимости
используйте CorelDRAW той же или более новой версии, чем исходный файл.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import zipfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# Установленный локально CorelDRAW 2024 (25.2). Именно под эту версию делается подмена.
VIA_PROGID = "CorelDRAW.Application.25"
VIA_CORE = 2500
VIA_MAJOR = 25
VIA_FORM = b"CDRR"

POWERSHELL_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ProgressPreference = 'SilentlyContinue'

function Emit-Progress {
    param([int]$Percent, [string]$Text)
    $line = "@@PROGRESS {0}`t{1}" -f $Percent, $Text
    [Console]::Out.WriteLine($line)
    [Console]::Out.Flush()
}

$hadApp = @(Get-Process -Name 'CorelDRW' -ErrorAction SilentlyContinue).Count -gt 0
$app = $null
$doc = $null
$doc2 = $null
$result = [ordered]@{ ok = $false; error = $null }

try {
    $app = New-Object -ComObject CorelDRAW.Application.25
    $src = $env:CDR_DOWN_SRC
    $out = $env:CDR_DOWN_OUT
    $ver = [int]$env:CDR_DOWN_VER

    Emit-Progress 24 'Открываю документ в CorelDRAW 25'
    $doc = $app.OpenDocument($src)
    $result.opened = $true
    $result.pages = [int]$doc.Pages.Count
    $result.shapes = [int]$doc.ActivePage.Shapes.Count
    Emit-Progress 40 'Документ открыт в CorelDRAW 25'

    $opts = $app.CreateStructSaveAsOptions()
    $opts.Version = $ver
    $opts.Overwrite = $true
    Emit-Progress 44 ("Сохраняю в версию CDR {0}" -f $ver)
    $doc.SaveAs($out, $opts)
    $result.saved = [bool](Test-Path -LiteralPath $out)
    if (-not $result.saved) { throw 'CorelDRAW не создал выходной файл' }

    try { $doc.Close(); $doc = $null } catch { }
    Emit-Progress 80 'Файл сохранён, проверяю открытие'

    $doc2 = $app.OpenDocument($out)
    $result.out_pages = [int]$doc2.Pages.Count
    $result.out_shapes = [int]$doc2.ActivePage.Shapes.Count
    $doc2.Close(); $doc2 = $null
    Emit-Progress 96 'Проверка пройдена'

    $result.ok = [bool]$result.saved
}
catch {
    $result.error = $_.Exception.Message
}
finally {
    if ($doc2) { try { $doc2.Close() } catch { } }
    if ($doc) { try { $doc.Close() } catch { } }
    if ($app -and -not $hadApp) { try { $app.Quit() } catch { } }
}

[Console]::Out.WriteLine(($result | ConvertTo-Json -Compress))
[Console]::Out.Flush()
"""


def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)


def read_core_version(zf: zipfile.ZipFile):
    """CoreVersion из META-INF/metadata.xml (2700 = v27.0) или None."""
    try:
        meta = zf.read("META-INF/metadata.xml")
    except KeyError:
        return None
    m = re.search(rb"<cdr:CoreVersion>(\d+)</cdr:CoreVersion>", meta)
    return int(m.group(1)) if m else None


def patch_root_dat(raw: bytes) -> bytes:
    """Подменяет версию в RIFF-заголовке content/root.dat на CorelDRAW 25 (CDRR, 25.0)."""
    b = bytearray(raw)
    if len(b) < 12 or bytes(b[:4]) != b"RIFF":
        raise ValueError("content/root.dat: не RIFF-файл")

    b[8:12] = VIA_FORM

    # Ищем только чанки верхнего уровня: fver и vrsn.
    found = {}
    pos = 12
    n = len(b)
    while pos + 8 <= n:
        cid = bytes(b[pos:pos + 4])
        size = struct.unpack_from("<I", b, pos + 4)[0]
        data_pos = pos + 8
        if data_pos + size > n:
            raise ValueError("content/root.dat: обрезанный RIFF-чанк")
        if cid in (b"fver", b"vrsn") and cid not in found:
            found[cid] = (data_pos, size)
        pos = data_pos + size + (size & 1)

    for cid, size in ((b"fver", 16), (b"vrsn", 16)):
        if cid not in found:
            raise ValueError(f"content/root.dat: не найден чанк {cid.decode()}")
        if found[cid][1] < size:
            raise ValueError(f"content/root.dat: короткий чанк {cid.decode()}")

    fver, _ = found[b"fver"]
    vrsn, _ = found[b"vrsn"]

    # Как в нативном файле CorelDRAW 25:
    # fver: ... core_version(u16) flags... major(u16);  vrsn: ... core_version(u16) ...
    struct.pack_into("<H", b, fver + 8, VIA_CORE)
    struct.pack_into("<H", b, fver + 14, VIA_MAJOR)
    struct.pack_into("<H", b, vrsn + 8, VIA_CORE)
    return bytes(b)


def make_spoofed_copy(src: str, tmpdir: str, progress=None):
    """Возвращает (путь_для_CorelDRAW, исходная_CoreVersion, была_ли_подмена)."""
    if progress is None:
        progress = lambda _pct, _text: None
    try:
        zf = zipfile.ZipFile(src, "r")
    except zipfile.BadZipFile:
        return os.path.abspath(src), None, False

    with zf:
        version = read_core_version(zf)
        if version is None or version <= VIA_CORE:
            return os.path.abspath(src), version, False

        names = set(zf.namelist())
        if "content/root.dat" not in names:
            raise ValueError("В файле нет content/root.dat — это не CDR ожидаемого формата")

        dst = os.path.join(tmpdir, "spoofed_via25.cdr")
        total_bytes = sum(max(0, i.file_size) for i in zf.infolist()) or 1
        done_bytes = 0
        with zipfile.ZipFile(dst, "w") as zout:
            for info in zf.infolist():
                data = zf.read(info.filename)
                if info.filename == "content/root.dat":
                    data = patch_root_dat(data)
                elif info.filename == "META-INF/metadata.xml":
                    data2 = re.sub(
                        rb"<cdr:CoreVersion>\d+</cdr:CoreVersion>",
                        f"<cdr:CoreVersion>{VIA_CORE}</cdr:CoreVersion>".encode("ascii"),
                        data,
                    )
                    if data2 == data and version > VIA_CORE:
                        raise ValueError("Не удалось обновить CoreVersion в META-INF/metadata.xml")
                    data = data2

                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.compress_type = info.compress_type if info.compress_type in (
                    zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED
                ) else zipfile.ZIP_DEFLATED
                zi.external_attr = info.external_attr
                zi.internal_attr = info.internal_attr
                zi.create_system = info.create_system
                zout.writestr(zi, data)
                done_bytes += max(0, info.file_size)
                pct = 4 + int(14 * done_bytes / total_bytes)
                progress(pct, "Готовлю временную копию для CorelDRAW 25")
        return os.path.abspath(dst), version, True


def find_powershell() -> str:
    for name in ("pwsh", "powershell"):
        path = shutil.which(name)
        if path:
            return path
    raise RuntimeError("Не найден PowerShell (pwsh/powershell)")


def run_corel_save(src_for_corel: str, out_path: str, target_version: int, timeout: int = 240, progress=None):
    if progress is None:
        progress = lambda _pct, _text: None
    ps = find_powershell()
    encoded = base64_utf16le(POWERSHELL_SCRIPT)
    env = os.environ.copy()
    env["CDR_DOWN_SRC"] = src_for_corel
    env["CDR_DOWN_OUT"] = out_path
    env["CDR_DOWN_VER"] = str(target_version)

    cmd = [
        ps, "-NoProfile", "-NonInteractive", "-STA",
        "-ExecutionPolicy", "Bypass",
        "-EncodedCommand", encoded,
    ]
    kwargs = {}
    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    proc = subprocess.Popen(
        cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8", errors="replace", bufsize=1, **kwargs
    )
    timed_out = threading.Event()

    def _kill_on_timeout():
        timed_out.set()
        try:
            proc.kill()
        except Exception:
            pass

    timer = threading.Timer(timeout, _kill_on_timeout)
    timer.daemon = True
    timer.start()
    lines = []
    try:
        for raw in proc.stdout:
            line = raw.rstrip("\r\n")
            if line.startswith("@@PROGRESS "):
                payload = line[len("@@PROGRESS "):]
                if "\t" in payload:
                    pct_s, text = payload.split("\t", 1)
                    try:
                        pct = max(0, min(100, int(pct_s.strip())))
                    except ValueError:
                        continue
                    try:
                        progress(pct, text.strip())
                    except Exception:
                        pass
            elif line:
                lines.append(line)
        proc.wait()
    finally:
        timer.cancel()
        try:
            if proc.stdout:
                proc.stdout.close()
        except Exception:
            pass

    stderr = proc.stderr.read() if proc.stderr else ""
    try:
        if proc.stderr:
            proc.stderr.close()
    except Exception:
        pass
    if timed_out.is_set():
        raise subprocess.TimeoutExpired(cmd, timeout)

    stdout = "\n".join(lines)
    data = None
    for line in reversed(lines):
        candidate = line.strip()
        if candidate.startswith("{") and candidate.endswith("}"):
            try:
                data = json.loads(candidate)
                break
            except json.JSONDecodeError:
                pass
    if data is None:
        raise RuntimeError(
            "CorelDRAW не вернул результат.\n"
            f"stdout: {stdout.strip()}\nstderr: {stderr.strip()}"
        )
    if not data.get("ok"):
        raise RuntimeError(data.get("error") or "CorelDRAW не смог открыть/сохранить файл")
    return data


def base64_utf16le(text: str) -> str:
    import base64
    return base64.b64encode(text.encode("utf-16-le")).decode("ascii")


def detect_source_version(path: str):
    """CoreVersion из CDR (2700 = v27.0) или None, если это не ZIP-CDR."""
    try:
        with zipfile.ZipFile(path, "r") as zf:
            return read_core_version(zf)
    except (zipfile.BadZipFile, OSError):
        return None


def convert_file(src: str, version: int, output: str | None = None, force: bool = False, log=None, progress=None) -> dict:
    """Пересохранить CDR src в версию version. Возвращает словарь с результатом.

    log(msg) вызывается по ходу работы (для CLI или GUI).
    progress(percent, text) получает только реальные этапы: 1..100.
    Исключения: FileExistsError (если output существует и не force), RuntimeError.
    """
    if log is None:
        log = lambda _msg: None
    if progress is None:
        progress = lambda _pct, _text: None

    progress(1, "Проверка файла")
    src = os.path.abspath(src)
    if not os.path.isfile(src):
        raise RuntimeError(f"Файл не найден: {src}")
    if not (1 <= version <= 25):
        raise RuntimeError("Целевая версия должна быть от 1 до 25 (реально проверены 16, 19, 24).")

    if output:
        out = os.path.abspath(output)
    else:
        stem, _ = os.path.splitext(src)
        out = f"{stem}_v{version}.cdr"
    if os.path.normcase(src) == os.path.normcase(out):
        raise RuntimeError("Выходной файл совпадает с исходным — перезапись исходника запрещена.")
    if os.path.exists(out) and not force:
        raise FileExistsError(out)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)

    progress(3, "Подготовка копии для CorelDRAW 25")
    with tempfile.TemporaryDirectory(prefix="cdrdsave-") as tmpdir:
        try:
            src_for_corel, src_ver, spoofed = make_spoofed_copy(src, tmpdir, progress=progress)
        except Exception as e:
            raise RuntimeError(f"Ошибка подготовки файла: {e}") from e

        src_text = f"v{src_ver // 100}.{src_ver % 100:02d}" if src_ver else "не определена"
        if src_ver and src_ver > VIA_CORE:
            log(f"Исходник: версия {src_text} — делаю временную копию, помеченную как v25.0.")
            progress(20, "Копия для CorelDRAW 25 готова")
        elif src_ver:
            log(f"Исходник: версия {src_text} — подмена версии не нужна.")
            progress(20, "Файл готов к открытию в CorelDRAW 25")
        else:
            log("Исходник: версия не определена — пробую открыть напрямую.")
            progress(20, "Файл готов к открытию в CorelDRAW 25")

        try:
            res = run_corel_save(src_for_corel, out, version, progress=progress)
        except subprocess.TimeoutExpired as e:
            raise RuntimeError(
                "CorelDRAW не ответил вовремя (возможно, открыто модальное окно). "
                "Проверьте CorelDRAW и повторите."
            ) from e
        except Exception as e:
            msg = f"Не удалось пересохранить: {e}"
            if spoofed:
                msg += ("\nПодмена версии не помогла: вероятно, файл использует структуры, "
                        "которых нет в CorelDRAW 25.")
            raise RuntimeError(msg) from e

    if not os.path.isfile(out):
        raise RuntimeError("CorelDRAW сообщил об успехе, но выходной файл не найден.")
    progress(100, "Готово")

    return {
        "out": out,
        "size": os.path.getsize(out),
        "version": version,
        "src_ver": src_ver,
        "spoofed": spoofed,
        "res": res,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Пересохранить CDR 27+ в старую версию (24/19/16/...) локально через CorelDRAW 2024 (v25)."
    )
    parser.add_argument("input", help="исходный .cdr (не изменяется)")
    parser.add_argument("version", type=int, help="целевая версия CDR, например 24, 19 или 16")
    parser.add_argument("-o", "--output", help="выходной файл (по умолчанию <имя>_v<версия>.cdr рядом с исходным)")
    parser.add_argument("--force", action="store_true", help="перезаписать существующий выходной файл")
    args = parser.parse_args(argv)

    try:
        info = convert_file(
            args.input, args.version, args.output, args.force,
            log=print,
            progress=lambda pct, text: print(f"  [{pct:3d}%] {text}"),
        )
    except FileExistsError as e:
        eprint(f"Файл уже существует: {e}\nУкажите другое имя через -o или добавьте --force.")
        return 1
    except Exception as e:
        eprint(str(e))
        return 1

    res = info["res"]
    print(f"Готово: {info['out']}")
    print(f"  версия: {info['version']} | размер: {info['size']} байт | страниц: {res.get('out_pages', '?')} | объектов на 1-й странице: {res.get('out_shapes', '?')}")
    print("  Проверка: файл успешно открыт в CorelDRAW 25 после сохранения.")
    if info["spoofed"]:
        print("  Внимание: версия была подменена для открытия; проверьте внешний вид и текст результата.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
