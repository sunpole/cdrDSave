# cdrDSave

[![version](https://img.shields.io/badge/version-0.2.2-blue.svg)](VERSION.txt)
[![npm](https://img.shields.io/npm/v/cdrdsave.svg)](https://www.npmjs.com/package/cdrdsave)
[![license: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![tests](https://img.shields.io/badge/tests-10%2F10-brightgreen)](docs/VERIFICATION.md)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/platform-Windows-0078D6?logo=windows&logoColor=white)](#requirements)
[![CorelDRAW 25](https://img.shields.io/badge/CorelDRAW-2024%20(v25)-E4404F)](#requirements)
[![Telegram](https://img.shields.io/badge/Telegram-@SunPole-26A5E4?logo=telegram&logoColor=white)](https://t.me/SunPole)

**A local Windows utility + dark Tkinter GUI + npm terminal CLI that re-saves CorelDRAW CDR 27+ files into older CDR versions
(24 / 19 / 16 / …) using the CorelDRAW 2024 (v25) already installed on the same PC — no CorelDRAW 27+ required.**

Start it with the **`cdrDSave.exe`** launcher (no console window), from a public git checkout, or install the npm package with
**`npm install -g cdrdsave@0.2.2`** (public registry; `npm install -g github:sunpole/cdrDSave` also works without auth). The launcher
and the GUI can receive updates from public GitHub (git fast-forward) or npm (`npm install -g cdrdsave@latest`) — always on explicit
request, never silently.

The engine substitutes only the format-version markers in a temporary copy of the CDR, opens that copy in CorelDRAW 25 through
COM, saves it with CorelDRAW's own Save As (verified versions: 24, 19, 16), and reopens the result to confirm it loads. The
original file is never modified. The GUI shows deterministic progress 0–100% driven by real stages, displays actual elapsed
time, keeps the last 10 opened files in a sidebar, and opens the updater with the **«Обновления»** footer button.

**Status:** public repository, version **0.2.2**, MIT License. npm package **`cdrdsave@0.2.2` is published publicly** (`latest` = 0.2.2,
27 files, 590.4 kB packed / 772.7 kB unpacked, shasum `374b7badb833ee06d012268066375f6592e672c6`). Checks on 2026-12-23: unit tests
**10/10 PASS**; `py_compile` OK; `node --check` OK; CLI via the npm shim v27.3 → **v24** PASS (and v16 via the Python CLI); GUI scenario
test **8 groups PASS**; launcher `cdrDSave.exe` GUI and `--update` PASS; updater git/GitHub `up_to_date` and git fast-forward update PASS
on a local test remote; registry install `npm install -g cdrdsave@0.2.2` PASS, `cdrdsave --version` → 0.2.2 and
`cdrdsave update --check` → npm channel `up_to_date`; `npm install -g github:sunpole/cdrDSave` PASS; taskbar icon fix verified. Also
verified: `npm install -g github:sunpole/cdrDSave`, `cdrdsave convert` from the npm shim, and clean-prefix tarball install. Version 0.2.1 replaced the generic blue download-arrow icon with a unique cdrDSave icon (a CDR page with a save badge); 0.2.2 sets an explicit AppUserModelID for the GUI/updater processes so the Windows taskbar shows this blue icon instead of grouping pythonw.exe under an unrelated pinned shortcut.
Independent acceptance, 125–150% scaling, and a controlled CorelDRAW failure remain **UNKNOWN**.
See [docs/VERIFICATION.md](docs/VERIFICATION.md).

> CorelDRAW is a trademark of Corel Corporation / Alludo. This is an unofficial community tool, not affiliated with or endorsed by Corel.

![cdrDSave GUI after saving a CDR v27 file to version 19 in CorelDRAW 25](docs/assets/cdrdsave-overview-dark.png)

*cdrDSave after saving `SUMMIT_240х330х100.cdr` (v27.3) to CDR 19 through the installed CorelDRAW 25: real progress at 100%, 10.5 s elapsed, 10 recent files, «Обновления» in the footer.*

## Why use it

- **Open a v27+ CDR on a PC that only has CorelDRAW 2024 (v25).** The utility works around the "file is newer than the application" check
  for files whose contents CorelDRAW 25 can read, then saves them in older formats (24 / 19 / 16 / …) using CorelDRAW's own Save As.
- **Three convenient entry points:** the root **`cdrDSave.exe`** launcher (double-click, no console), the npm terminal command
  **`cdrdsave`**, or plain Python from a checkout. All source scripts live in subfolders (`src/`, `gui/`, `bin/`, `scripts/`, `tests/`),
  so the project root stays clean: launcher, docs, configs and `assets/`.
- **Updates from GitHub or npm, on demand.** Check and install newer versions from the GUI/updater dialog or terminal; the updater uses
  git fast-forward for a checkout and npm for a globally installed package. No background checks, no telemetry, no stored tokens.
- **Local and dependency-free at runtime.** Python standard library + Tkinter; Node.js built-ins only for the optional npm wrapper;
  the launcher is a tiny C# WinExe built from `scripts/launcher/Program.cs`. No pip or npm runtime dependencies, no GitHub Actions.
- **Deterministic, honest progress.** 0–100% follows real stages — file check → temporary copy → open in CorelDRAW 25 → save → verify —
  with the percentage, a text status, and actual elapsed time. There is no endless spinning ring.
- **Designed for daily use.** Dark interface in the spirit of professional graphics tools, version tiles 24 / 19 / 16 with a non-color
  `✓` marker, a "Другая версия ▾" menu for 25–11, last 10 opened files, missing-file markers, a separate journal window, and no console.
- **The original stays untouched.** Only a temporary copy is patched; the output goes to the chosen path (same folder by default,
  `<name>_v<version>.cdr`). Overwriting an existing output requires confirmation in the GUI or `--force` in the CLI.

## Quick start

### Requirements

- Windows 10/11, Python 3.10+ with Tkinter (tested on Python 3.14.10, Tk 9.0.4), PowerShell 5.1+ or PowerShell 7.
- Locally installed and licensed **CorelDRAW 2024 (v25)** with COM automation registered as `CorelDRAW.Application.25`
  (tested with CorelDRAW 2024 25.2.1.313).
- For the npm wrapper/package only: Node.js 18+ (tested on Node 26.14.0 / npm 11.21.3). No runtime npm dependencies.
- For updates: public GitHub and the public npm registry; no special credentials or tokens are needed.
- **From scratch with dependency checks and troubleshooting:** see [docs/INSTALL.md](docs/INSTALL.md).

### Option A — launcher `cdrDSave.exe` (recommended on Windows)

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
.\scripts\install.ps1          # checks Python/COM, creates %USERPROFILE%\Tools\cdrDSave.lnk → cdrDSave.exe
```

Double-click **`cdrDSave.exe`** in the project root (or the shortcut). The launcher starts the GUI through `pythonw.exe` without a
console window. `cdrDSave.exe --update` opens the updater dialog; `cdrDSave.exe --version` and `--help` show a short message box.
The launcher is a 54 KB C# WinExe built from source — Python 3.10+ and CorelDRAW 25 are still required.

To rebuild the launcher from source:

```powershell
.\scripts\build-launcher.ps1
```

Use `-ShortcutPath` to place the shortcut elsewhere (for example on the Desktop):
`.\scripts\install.ps1 -ShortcutPath "$env:USERPROFILE\Desktop\cdrDSave.lnk"`.

### Option B — install via npm and work in the terminal

```powershell
npm install -g cdrdsave@0.2.2
# or from GitHub: npm install -g github:sunpole/cdrDSave
cdrdsave                           # open the GUI (no console window)
cdrdsave convert "C:\art\layout.cdr" 24 -o "C:\art\layout_v24.cdr"
cdrdsave "C:\art\layout.cdr" 19    # shortcut for convert
cdrdsave update --check            # check GitHub/npm for updates
cdrdsave update                    # check and install an available update
cdrdsave --version
cdrdsave --help
```

The npm package is Windows-only (`"os": ["win32"]`); Node.js 18+ is used only as a thin wrapper around Python. `cdrdsave update`
works for both channels: a git checkout fast-forwards from public GitHub, and a global npm install updates via
`npm install -g cdrdsave@latest`. `cdrdsave update --check` prints the result and exits with code 0 (up to date), 10 (update available)
or 1 (error/unavailable).

### Option C — run the scripts directly without npm

```powershell
pythonw gui\cdrdsave_gui.pyw                                  # GUI, no console
python src\cdrdsave.py "C:\art\layout.cdr" 24 -o "C:\art\out.cdr"
python src\cdrdsave.py "C:\art\layout.cdr" 16
python src\cdrdsave_update.py --check                         # updater CLI
python src\cdrdsave_update.py --apply
```

By default the CLI writes `<name>_v<version>.cdr` next to the source; existing output is not overwritten without `--force`.

### Use the GUI

1. Choose the source CDR with **«Выбрать…»** (the detected version, e.g. `v27.0`, appears next to the file name).
2. Pick the target version tile **24 / 19 / 16**, or open **«Другая версия ▾»** for 25–11.
3. The output path is filled automatically (`<name>_v<version>.cdr` next to the source); press **«Обзор…»** to choose another folder,
   or **«Рядом с исходником»** to return to the default.
4. Press **«Пересохранить в CDR N»**. The progress bar shows 0–100% by real stages and actual elapsed time; the finished file is
   reopened in CorelDRAW 25 for verification. **«Показать в папке»** opens Explorer with the result selected.
5. Recent files are kept in the right sidebar (up to 10; click to reopen; missing files are marked; **«Очистить историю»** clears the list
   after confirmation). **«Журнал»** opens the technical log; **«Обновления»** opens the updater dialog.

## Updates from GitHub / npm

The updater (`src/cdrdsave_update.py`) has a dark Tk dialog and CLI modes. Open it via **«Обновления»** in the GUI footer,
`cdrDSave.exe --update`, or `python src\cdrdsave_update.py --gui`; use `cdrdsave update ...` from npm.

| Install kind | How updates are fetched | Apply behaviour |
|---|---|---|
| Git checkout (`cdrDSave.exe` / clone) | `git fetch origin refs/heads/main:refs/remotes/origin/main` | **Fast-forward only** (`git merge --ff-only origin/main`) when the working tree is clean; dirty tree or diverged branch → update disabled with an explanation; no `reset --hard`, no force |
| npm global install (`node_modules\cdrdsave`) | `npm view cdrdsave version --json` | Compares with `VERSION.txt`; runs `npm install -g cdrdsave@latest` when a newer version exists |
| Portable/manual copy | — | Shows the GitHub Releases URL; automatic update is not available |

Network access happens **only** when you click the updater/check or run an update command; there is no background polling or telemetry.
The repository and npm package are public, so both channels work anonymously; the updater never reads, stores, or prints tokens.
After an update, restart cdrDSave to load the new version. The updater refuses destructive recovery on a diverged branch.

## Features

- **Launcher exe:** `cdrDSave.exe` (WinExe, ~54 KB, icon/title, no console) — double-click opens the GUI; `--update` opens the updater;
  `--version` / `--help` show message boxes; source in `scripts/launcher/Program.cs`, built with the .NET Framework 4.x `csc.exe`.
- **npm CLI:** `cdrdsave` (Node ESM wrapper, zero third-party dependencies) with `gui`, `convert`, direct `<file.cdr> <version>`,
  `update [--check|--gui]`, `--version`, `--help`; works from a terminal or via `npx`.
- **Version selector:** primary tiles 24 / 19 / 16 (checked on this PC) and a dark dropdown menu for the other target versions 25–11.
- **Deterministic progress and time:** real callbacks from the engine stages (`1→3→4…18→20→24→40→44→80→96→100`), an elapsed timer
  updated every 100 ms, a green 100% bar on success, and a red bar at the current stage on failure.
- **Recent files:** up to 10 paths with CDR badges, missing-file highlighting, empty state, and confirmed history clearing.
  Stored only locally in `%APPDATA%\cdrdsave\settings.json` (paths and last target version; no document contents).
- **Journal:** separate dark window with technical steps and paths (no artwork or text content).
- **Updater dialog:** dark themed, shows channel, installed version, latest version/commits, GitHub Releases link, «Проверить обновления»,
  «Установить обновление» (only when applicable), «Закрыть».
- **Accessibility and keyboard:** focusable buttons, version tiles and recent rows; Return/Space activate tiles and rows;
  selected tile has a `✓` mark; normal text contrast is at least 4.5:1 (white on the primary button 5.06:1, hover 4.76:1).
- **Safe defaults:** source is never overwritten; output path is explicit; a missing or malformed file fails early with a clear message;
  CorelDRAW modal windows are reported as a timeout instead of hanging the GUI.
- **No runtime dependencies, no telemetry, no GitHub Actions.**

## How it works

1. The engine reads the source CDR (a ZIP container), copies it into a temporary folder, and changes only version markers in the copy:
   `content/root.dat` (`CDRU` → `CDRR`, 2700 → 2500, 27 → 25; `vrsn` 2700 → 2500) and `META-INF/metadata.xml`
   (`CoreVersion` 2700 → 2500). `AppVersion` and all document data stay untouched.
2. CorelDRAW 25 opens the patched temporary copy via COM (`CorelDRAW.Application.25`, through PowerShell). The engine reports the real
   stage, then calls CorelDRAW's own `Save As` with the requested CDR version (24 / 19 / 16 / …).
3. The result is reopened in CorelDRAW 25 to confirm it loads; page/object counts are logged. The temporary copy is removed when the run
   finishes. The source file is never written to.

## Limitations and honesty

- **Unofficial version substitution, not a converter of new format features.** CorelDRAW 25 only reads what it understands. A v27+ document
  that uses new effects, objects, or structures may fail to open, render incompletely, or lose formatting. Always inspect the result
  (appearance, text, fonts, effects, curves) before printing or sending it.
- **Lossless down-saving is guaranteed only by CorelDRAW of the source version or newer** (its built-in File → Save As → Version).
  cdrDSave is a practical local workaround when only CorelDRAW 25 is installed.
- **Tested scope:** a simple 1-page, 27-object document (`SUMMIT_240х330х100.cdr`, v27.3) saved to v24, v19 and v16; all results opened
  in CorelDRAW 25 with matching preview. Complex multi-page documents, text-heavy layouts, external fonts, bitmaps, and embedded
  objects were not verified in this version.
- **Launcher is unsigned:** `cdrDSave.exe` is compiled locally from the included C# source; there is no code-signing certificate, so
  SmartScreen may warn if the file was downloaded from the internet. It is a launcher, not a bundled Python runtime: Python 3.10+ and
  CorelDRAW 25 are still required.
- **Updater scope:** auto-update works for a git checkout (public GitHub) and a global npm install (`cdrdsave@0.2.2` is published;
  `cdrdsave update --check` from the registry install reports `up_to_date`). A manual/portable copy only gets a link; a git checkout with
  local changes or a diverged branch refuses to update. The git "update available → fast-forward" path is verified on a local test remote;
  applying a future release on a real changed GitHub repository/npm registry is not yet observed (UNKNOWN).
- **Not verified:** independent acceptance, Windows 10, display scaling 125–150%, and a controlled CorelDRAW failure. See
  [docs/VERIFICATION.md](docs/VERIFICATION.md).
- **Supported app version:** CorelDRAW 2024 (v25) only. For another installed CorelDRAW version, change the `VIA_*` constants in
  `src/cdrdsave.py`, review `POWERSHELL_SCRIPT`, and retest. Keep CorelDRAW free of modal dialogs (for example font substitution) while a
  conversion runs; a modal dialog can make the automation wait until timeout.
- **No bundled fonts or CorelDRAW components.** The interface uses Segoe UI Variable shipped with Windows 11 and falls back to Segoe UI.

## Development and tests

Unit tests use synthetic ZIP/RIFF data and do not need CorelDRAW or network; they also cover updater helpers (version compare, channel
detection, manual-copy behaviour):

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
python -m unittest discover -s tests -v
python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw
node --check bin\cdrdsave.mjs
npm pack --dry-run
```

Current local result: **10/10 unit tests PASS**; `py_compile` OK; `node --check` OK; `npm pack` produces 27 files (~590 KB).
Full conversion checks require CorelDRAW 25 on the same PC:

```powershell
python src\cdrdsave.py "C:\path\sample_v27.cdr" 24 -o "C:\path\out_v24.cdr"
pythonw gui\cdrdsave_gui.pyw
.\scripts\build-launcher.ps1
```

The GUI and engine were additionally verified visually and with an 8-group scenario test, the launcher and updater were exercised,
and the npm package was installed into a clean prefix and used from its shim; details and evidence are in
[docs/VERIFICATION.md](docs/VERIFICATION.md). GitHub Actions are intentionally not used; run checks locally.

**Contributing / collaboration:** start with [docs/INSTALL.md](docs/INSTALL.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [CONTRIBUTING.md](CONTRIBUTING.md); release steps are in [PUBLISHING.md](PUBLISHING.md), media notes in [docs/MEDIA.md](docs/MEDIA.md).
Issues and pull requests are welcome; labels `good first issue` and `help wanted` mark beginner-friendly tasks.

## Project layout

The root stays clean: the only executable is the launcher, while every script lives deeper in its own folder.

| Path | Purpose |
|---|---|
| `cdrDSave.exe` | Compiled C# WinExe launcher: GUI via `pythonw.exe` without console; `--update`, `--version`, `--help` |
| `package.json` | npm package `cdrdsave` (version 0.2.2): `bin` → `bin/cdrdsave.mjs`, file whitelist, `npm test` |
| `bin/cdrdsave.mjs` | Node ESM terminal wrapper (built-ins only): `gui`, `convert`, direct `<file.cdr> <version>`, `update`, `--version`, `--help` |
| `src/cdrdsave.py` | Engine and CLI: ZIP/RIFF version patching, CorelDRAW 25 COM automation through PowerShell, real-stage progress, validation |
| `src/cdrdsave_update.py` | Updater CLI + dark Tk dialog: git fast-forward / npm global update / manual link; no tokens stored |
| `gui/cdrdsave_gui.pyw` | Dark Tkinter GUI for `pythonw.exe`: cards, version tiles/menu, deterministic progress, recent files, journal, «Обновления» |
| `scripts/launcher/Program.cs` | C# 5 source of `cdrDSave.exe` (WinExe, no external packages) |
| `scripts/build-launcher.ps1` | Builds `cdrDSave.exe` with the built-in .NET Framework 4.x `csc.exe` |
| `scripts/install.ps1` | Local shortcut installer/remover with Python and CorelDRAW COM checks; points the shortcut to `cdrDSave.exe` |
| `tests/test_cdrdsave.py` | 10 unit tests on synthetic RIFF/ZIP data + updater helpers (no CorelDRAW, no network) |
| `docs/VERIFICATION.md` | Verification record: what was checked, limits, how to repeat |
| `docs/ROADMAP.md` | Deferred plans (not December 2026): public access, any CorelDRAW version, unified dependencies-first installer; open questions |
| `docs/INSTALL.md` | Step-by-step installation from scratch: dependencies, checks, launcher/npm/source, updates, troubleshooting |
| `docs/ARCHITECTURE.md` | Contributor guide: code map, conversion data flow, GUI/AUMID, updater, launcher, npm wrapper, tests |
| `docs/MEDIA.md` | Screenshots/social preview assets, how they were captured, updating and alt text |
| `PUBLISHING.md` | Release/publication checklist: version sync, checks, tag/Release, npm publish web-auth/OTP, verification |
| `docs/assets/` | GUI screenshots (`cdrdsave-overview-dark.png`, `cdrdsave-ready-dark.png`) and social preview (`cdrdsave-social.png`) |
| `.github/` | Issue forms and pull request template |
| `README.md`, `CHANGELOG.md`, `VERSION.txt`, `LICENSE`, `CREDITS.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | Documentation and project policies |

## Roadmap

Plans for after December 2026 (deferred, not started yet): public GitHub/npm access for everyone, support for any installed CorelDRAW version, and one centralized installer that installs required dependencies first and then the client. Details and open questions: [docs/ROADMAP.md](docs/ROADMAP.md).

## Contributing, credits, license

- **Contributing:** see [CONTRIBUTING.md](CONTRIBUTING.md); bugs and ideas via GitHub Issues. Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
- **Collaboration:** the repository is public and open for contributors; read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), pick an issue labeled `good first issue` or `help wanted`, or open a bug/feature issue. Never post secrets or confidential CDR files.
- **Security:** see [SECURITY.md](SECURITY.md) for the local-only surface, updater network scope, and private reporting.
- **AI disclosure:** developed with **DeepSeek V4.1 Flash 1214** — see [CREDITS.md](CREDITS.md) for details and third-party credits.
- **License:** [MIT](LICENSE).
- **Version source of truth:** `VERSION.txt`; keep `package.json`, [CHANGELOG.md](CHANGELOG.md), `README.md`, and the version badge in sync.
- **Status:** version **0.2.2** (2026-12-23), public repository `sunpole/cdrDSave`, branch `main`; npm `cdrdsave@0.2.2` published.

**Contacts:** GitHub Issues in this repository · Telegram [@SunPole](https://t.me/SunPole) · Maintainer [@sunpole](https://github.com/sunpole)

---

# cdrDSave (русский)

**Локальная Windows-утилита с тёмной Tkinter-оболочкой и терминальной командой npm: пересохраняет CDR 27+ в старые версии
(24 / 19 / 16 / …) через установленный на том же ПК CorelDRAW 2024 (v25) — без CorelDRAW 27+.**

Запускается через **`cdrDSave.exe`** (без окна консоли), из публичного git-клона или через npm-установку
**`npm install -g cdrdsave@0.2.2`** (публичный registry; `npm install -g github:sunpole/cdrDSave` тоже работает без авторизации).
Запускатор и GUI умеют получать обновления из публичного GitHub (git fast-forward) или npm (`npm install -g cdrdsave@latest`) —
только по явному запросу, без фоновых проверок и телеметрии.

Во временной копии CDR подменяются только маркеры версии; копия открывается в CorelDRAW 25 по COM, сохраняется штатным
`Save As` в выбранную старую версию и повторно открывается для проверки. Оригинал не изменяется. Оболочка показывает
детерминированный прогресс 0–100% по реальным этапам и фактическое время, хранит последние 10 открытых файлов; кнопка
**«Обновления»** в нижней строке открывает окно обновлений.

**Статус:** публичный репозиторий, версия **0.2.2**, лицензия MIT. npm-пакет **`cdrdsave@0.2.2` опубликован публично** (`latest` = 0.2.2,
27 файлов, 590,4 КБ packed / 772,7 КБ unpacked, shasum `374b7badb833ee06d012268066375f6592e672c6`). Проверки 23.12.2026: модульные
тесты **10/10 PASS**; `py_compile` OK; `node --check` OK; CLI через npm-шим v27.3 → **v24** PASS (и v16 через Python CLI); GUI-сценарий
**8 групп PASS**; запускатор `cdrDSave.exe` (GUI и `--update`) PASS; обновления git/GitHub — `up_to_date` и локальный fast-forward PASS;
установка из registry `npm install -g cdrdsave@0.2.2` PASS, `cdrdsave --version` → 0.2.2, `cdrdsave update --check` → npm-канал
`up_to_date`; `npm install -g github:sunpole/cdrDSave` PASS; исправление иконки в панели задач проверено. Независимая приёмка,
масштаб 125–150% и контролируемый отказ CorelDRAW — **UNKNOWN**. Подробности — в [docs/VERIFICATION.md](docs/VERIFICATION.md).

![Интерфейс cdrDSave после сохранения CDR v27 в версию 19 через CorelDRAW 25](docs/assets/cdrdsave-overview-dark.png)

*cdrDSave после сохранения `SUMMIT_240х330х100.cdr` (v27.3) в CDR 19: прогресс 100%, 10,5 с, 10 последних файлов, «Обновления» внизу.*

## Зачем

- **Открыть CDR 27+ там, где установлен только CorelDRAW 2024 (v25).** Утилита обходит проверку «файл новее программы» для документов,
  которые CorelDRAW 25 способен прочитать, и сохраняет их в старые форматы (24 / 19 / 16 / …) штатным `Save As`.
- **Три способа запуска:** корневой **`cdrDSave.exe`** (двойной щелчок, без консоли), терминальная команда **`cdrdsave`** из npm
  или напрямую Python из репозитория. Все скрипты лежат глубже в папках (`src/`, `gui/`, `bin/`, `scripts/`, `tests/`) — в корне
  остаются только запускатор, документация, конфиги и `assets/`.
- **Обновления из GitHub или npm по запросу.** Окно обновлений или терминал: для git-клона — `fetch` + fast-forward, для глобального
  npm-пакета — `npm install -g cdrdsave@latest`. Без фоновых проверок, телеметрии и хранения токенов.
- **Локально и без runtime-зависимостей.** Только стандартная библиотека Python + Tkinter; Node.js (встроенные модули) нужен лишь для
  npm-обёртки; запускатор — маленький C# WinExe, собранный из `scripts/launcher/Program.cs`. Никаких pip/npm-зависимостей и GitHub Actions.
- **Честный детерминированный прогресс.** 0–100% по реальным этапам: проверка файла → временная копия → открытие в CorelDRAW 25 →
  сохранение → проверка; рядом процент, текст этапа и фактическое время. «Бесконечного» индикатора нет.
- **Удобно на каждый день.** Тёмный интерфейс в духе профессиональных графических редакторов, плитки версий 24 / 19 / 16 с отметкой `✓`
  (не только цветом), меню «Другая версия ▾» (25–11), последние 10 файлов, пометка отсутствующих, отдельное окно журнала, запуск без консоли.
- **Оригинал не трогается.** Патчится только временная копия; результат пишется в выбранное место (по умолчанию рядом с исходником,
  `<имя>_v<версия>.cdr`). Перезапись существующего результата — только после подтверждения в GUI или с `--force` в CLI.

## Быстрый старт

**Требования:** Windows 10/11, Python 3.10+ с Tkinter (проверено на Python 3.14.10, Tk 9.0.4), PowerShell 5.1+ или 7,
установленный и лицензированный **CorelDRAW 2024 (v25)** с COM-регистрацией `CorelDRAW.Application.25` (проверено на 25.2.1.313).
Для npm-обёртки/пакета — Node.js 18+ (проверено на Node 26.14.0 / npm 11.21.3), runtime-зависимостей npm нет.
Для обновлений — публичный GitHub и публичный npm registry; особые учётные данные не нужны.
- **Установка с нуля, зависимости и решение проблем:** см. [docs/INSTALL.md](docs/INSTALL.md).

**Вариант A — запускатор `cdrDSave.exe`:**

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
.\scripts\install.ps1          # проверит Python/COM и создаст %USERPROFILE%\Tools\cdrDSave.lnk → cdrDSave.exe
```

Двойной щелчок по **`cdrDSave.exe`** в корне (или по ярлыку) открывает GUI через `pythonw.exe` без окна консоли.
`cdrDSave.exe --update` открывает окно обновлений; `--version` и `--help` показывают короткое сообщение. Запускатор — C# WinExe
(~54 КБ), собранный из исходника; Python 3.10+ и CorelDRAW 25 всё ещё нужны. Пересборка: `.\scripts\build-launcher.ps1`.
Другой путь ярлыка: `.\scripts\install.ps1 -ShortcutPath "$env:USERPROFILE\Desktop\cdrDSave.lnk"`.

**Вариант B — npm и терминал:**

```powershell
npm install -g cdrdsave@0.2.2
# или с GitHub: npm install -g github:sunpole/cdrDSave
cdrdsave                           # открыть GUI (без консоли)
cdrdsave convert "C:\art\layout.cdr" 24 -o "C:\art\layout_v24.cdr"
cdrdsave "C:\art\layout.cdr" 19    # сокращение для convert
cdrdsave update --check            # проверить обновления в GitHub/npm
cdrdsave update                    # проверить и установить обновление
cdrdsave --version
cdrdsave --help
```

Пакет только для Windows (`"os": ["win32"]`); Node.js 18+ используется только как тонкая обёртка вокруг Python. `cdrdsave update`
работает для обоих каналов: git-клон обновляется fast-forward из публичного GitHub, глобальная npm-установка —
`npm install -g cdrdsave@latest`. `cdrdsave update --check` выходит с кодом 0 (актуально), 10 (есть обновление) или 1 (ошибка/недоступно).

**Вариант C — напрямую Python:**

```powershell
pythonw gui\cdrdsave_gui.pyw                                  # GUI без консоли
python src\cdrdsave.py "C:\art\layout.cdr" 24 -o "C:\art\out.cdr"
python src\cdrdsave.py "C:\art\layout.cdr" 16
python src\cdrdsave_update.py --check                         # CLI обновлений
python src\cdrdsave_update.py --apply
```

По умолчанию результат пишется рядом с исходником: `<имя>_v<версия>.cdr`; существующий файл не перезаписывается без `--force`.

**В GUI:** **«Выбрать…»** — исходный CDR (рядом версия, например `v27.0`); выбрать плитку **24 / 19 / 16** или **«Другая версия ▾»**
(25–11); путь сохранения подставляется сам (`<имя>_v<версия>.cdr`), **«Обзор…»** — другое место, **«Рядом с исходником»** — вернуть
умолчание; **«Пересохранить в CDR N»** — реальный прогресс 0–100% и время, затем проверка повторным открытием в CorelDRAW 25;
**«Показать в папке»** — Проводник с результатом. Справа — последние 10 файлов (нажатие открывает снова, отсутствующие помечаются,
**«Очистить историю»** спрашивает подтверждение). Внизу — **«Журнал»** и **«Обновления»**.

## Обновления из GitHub / npm

Модуль `src/cdrdsave_update.py` имеет тёмное Tk-окно и режимы CLI. Открыть: **«Обновления»** в нижней строке GUI,
`cdrDSave.exe --update` или `python src\cdrdsave_update.py --gui`; из npm — `cdrdsave update ...`.

| Тип установки | Откуда берутся обновления | Как применяются |
|---|---|---|
| Git-клон (`cdrDSave.exe` / clone) | `git fetch origin refs/heads/main:refs/remotes/origin/main` | Только **fast-forward** (`git merge --ff-only origin/main`) при чистом рабочем дереве; при локальных изменениях или расхождении веток обновление отключается с пояснением; без `reset --hard` и force |
| Глобальная установка npm (`node_modules\cdrdsave`) | `npm view cdrdsave version --json` | Сравнение с `VERSION.txt`; при новой версии — `npm install -g cdrdsave@latest` |
| Локальная/переносимая копия | — | Показывает ссылку на GitHub Releases; автообновление недоступно |

Сеть используется **только** при нажатии «Обновления»/«Проверить» или запуске команды обновления; фоновых опросов и телеметрии нет.
Репозиторий и npm-пакет публичные, поэтому оба канала работают анонимно; модуль не читает, не хранит и не печатает токены.
После обновления перезапустите cdrDSave. При разошедшейся ветке обновление не пытается перезаписывать историю силой.

## Возможности

- **Запускатор exe:** `cdrDSave.exe` (WinExe ~54 КБ, иконка, без консоли): двойной щелчок — GUI, `--update` — окно обновлений,
  `--version`/`--help` — сообщения; исходник `scripts/launcher/Program.cs`, сборка встроенным .NET Framework 4.x `csc.exe`.
- **npm CLI:** `cdrdsave` (Node ESM-обёртка без сторонних зависимостей): `gui`, `convert`, напрямую `<file.cdr> <version>`,
  `update [--check|--gui]`, `--version`, `--help`.
- **Выбор версии:** основные плитки 24 / 19 / 16 (проверены на этом ПК) и тёмное меню остальных версий 25–11.
- **Прогресс и время:** реальные события этапов (`1→3→4…18→20→24→40→44→80→96→100`), таймер каждые 100 мс, зелёная полоса 100%
  при успехе и красная на текущем этапе при ошибке.
- **Последние файлы:** до 10 путей с бейджем CDR, пометка отсутствующих, пустое состояние, очистка истории с подтверждением;
  хранятся только локально в `%APPDATA%\cdrdsave\settings.json` (пути и последняя версия; содержимое макета не пишется).
- **Журнал:** отдельное тёмное окно с техническими шагами и путями (без содержимого макета).
- **Окно обновлений:** канал, установленная версия, новая версия/коммиты, ссылка на GitHub Releases, «Проверить обновления»,
  «Установить обновление» (только когда применимо), «Закрыть».
- **Доступность:** фокус на кнопках, плитках и строках истории; Return/Space активируют плитки и строки; выбранная плитка отмечена `✓`;
  контраст обычного текста ≥ 4,5:1 (белый на главной кнопке 5,06:1, hover 4,76:1).
- **Безопасные умолчания:** исходник не перезаписывается; путь результата задаётся явно; ошибки и модальные окна CorelDRAW
  не подвешивают оболочку (таймаут с сообщением).
- **Нет runtime-зависимостей, телеметрии и GitHub Actions.**

## Как это работает

1. Движок читает исходный CDR (ZIP-контейнер), копирует его во временную папку и меняет в копии только маркеры версии:
   `content/root.dat` (`CDRU` → `CDRR`, 2700 → 2500, 27 → 25; `vrsn` 2700 → 2500) и `META-INF/metadata.xml`
   (`CoreVersion` 2700 → 2500). `AppVersion` и данные документа не изменяются.
2. CorelDRAW 25 открывает исправленную временную копию по COM (`CorelDRAW.Application.25`, через PowerShell). Движок сообщает
   реальный этап, затем вызывается штатный `Save As` CorelDRAW в нужную версию (24 / 19 / 16 / …).
3. Результат повторно открывается в CorelDRAW 25 для проверки; число страниц и объектов пишется в журнал. Временная копия удаляется
   по завершении; исходный файл не изменяется.

## Ограничения и честность

- **Неофициальная подмена версии, а не конвертация новых возможностей формата.** CorelDRAW 25 читает только то, что понимает.
  Документ v27+ с новыми эффектами, объектами или структурами может не открыться, отобразиться неполно или потерять оформление.
  Всегда проверяйте результат (внешний вид, текст, шрифты, эффекты, кривые) перед печатью или отправкой.
- **Сохранение без потерь гарантирует только CorelDRAW версии не ниже исходной** (штатное «Файл → Сохранить как → Версия»).
  cdrDSave — практический локальный обход, когда установлен только CorelDRAW 25.
- **Проверенная область:** простой документ на 1 страницу, 27 объектов (`SUMMIT_240х330х100.cdr`, v27.3), сохранённый в v24, v19 и v16;
  все результаты открылись в CorelDRAW 25, превью совпало. Сложные многостраничные макеты, тексты, внешние шрифты, растры и
  внедрённые объекты в этой версии не проверялись.
- **Запускатор не подписан:** `cdrDSave.exe` собран локально из приложенного C#-исходника; сертификата подписи нет, поэтому SmartScreen
  может предупредить, если файл скачан из интернета. Это запускатор, а не встроенный Python: Python 3.10+ и CorelDRAW 25 всё ещё нужны.
- **Область обновлений:** автообновление работает для git-клона (публичный GitHub) и глобальной npm-установки (`cdrdsave@0.2.2`
  опубликован; `cdrdsave update --check` из registry-установки сообщает `up_to_date`). Переносимая копия получает только ссылку;
  git-клон с локальными изменениями или разошедшейся веткой обновляться отказывается. Путь «есть обновление → fast-forward» проверен
  для git через локальный тестовый remote; применение будущего релиза на реальном изменённом GitHub-репозитории/npm registry пока не
  наблюдалось (UNKNOWN).
- **Не проверено:** независимая приёмка, Windows 10, масштаб 125–150%, контролируемый отказ CorelDRAW — см. [docs/VERIFICATION.md](docs/VERIFICATION.md).
- **Поддерживаемая версия приложения:** только CorelDRAW 2024 (v25). Для другой версии нужно изменить константы `VIA_*` в
  `src/cdrdsave.py`, проверить `POWERSHELL_SCRIPT` и повторить тесты. Во время пересохранения в CorelDRAW не должно быть модальных окон
  (например, замены шрифтов) — иначе автоматизация ждёт до таймаута.
- **Шрифты и компоненты CorelDRAW не поставляются.** Интерфейс использует системный Segoe UI Variable (Windows 11) с откатом на Segoe UI.

## Разработка и проверки

Модульные тесты используют синтетические ZIP/RIFF-данные и не требуют CorelDRAW или сети; также проверяются помощники обновлений
(сравнение версий, определение канала, поведение ручной копии):

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
python -m unittest discover -s tests -v
python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw
node --check bin\cdrdsave.mjs
npm pack --dry-run
```

Текущий локальный результат: **10/10 модульных тестов PASS**; `py_compile` OK; `node --check` OK; `npm pack` — 27 файлов (~590 КБ).
Полные проверки конвертации требуют CorelDRAW 25:

```powershell
python src\cdrdsave.py "C:\path\sample_v27.cdr" 24 -o "C:\path\out_v24.cdr"
pythonw gui\cdrdsave_gui.pyw
.\scripts\build-launcher.ps1
```

Дополнительно проверены визуально GUI и движок, сценарный GUI-тест из 8 групп, запускатор и обновления, а также npm-пакет,
установленный в чистый префикс и вызванный через шим; доказательства и инструкции — в [docs/VERIFICATION.md](docs/VERIFICATION.md).
GitHub Actions намеренно не используются — проверки запускаются локально.

**Участие и совместная работа:** начните с [docs/INSTALL.md](docs/INSTALL.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [CONTRIBUTING.md](CONTRIBUTING.md); релиз — [PUBLISHING.md](PUBLISHING.md), медиа — [docs/MEDIA.md](docs/MEDIA.md).
Issues и pull request'ы приветствуются; метки `good first issue` и `help wanted` отмечают задачи для новичков.

## Структура проекта

В корне остаётся только запускатор; все скрипты — глубже в своих папках.

| Путь | Назначение |
|---|---|
| `cdrDSave.exe` | Скомпилированный C# WinExe-запускатор: GUI через `pythonw.exe` без консоли; `--update`, `--version`, `--help` |
| `package.json` | npm-пакет `cdrdsave` (версия 0.2.2): `bin` → `bin/cdrdsave.mjs`, белый список файлов, `npm test` |
| `bin/cdrdsave.mjs` | Терминальная Node ESM-обёртка (только встроенные модули): `gui`, `convert`, напрямую `<file.cdr> <version>`, `update`, `--version`, `--help` |
| `src/cdrdsave.py` | Движок и CLI: подмена маркеров версии в ZIP/RIFF, автоматизация CorelDRAW 25 по COM через PowerShell, реальный прогресс, валидация |
| `src/cdrdsave_update.py` | Обновления CLI + тёмное Tk-окно: git fast-forward / npm global / ссылка для ручной копии; токены не хранятся |
| `gui/cdrdsave_gui.pyw` | Тёмная Tkinter-оболочка для `pythonw.exe`: карточки, плитки/меню версий, прогресс, последние файлы, журнал, «Обновления» |
| `scripts/launcher/Program.cs` | Исходник `cdrDSave.exe` на C# 5 (WinExe, без внешних пакетов) |
| `scripts/build-launcher.ps1` | Сборка `cdrDSave.exe` встроенным .NET Framework 4.x `csc.exe` |
| `scripts/install.ps1` | Локальный установщик/удалятор ярлыка с проверкой Python и COM CorelDRAW; ярлык ведёт на `cdrDSave.exe` |
| `tests/test_cdrdsave.py` | 10 модульных тестов на синтетических RIFF/ZIP-данных и помощниках обновлений (без CorelDRAW и сети) |
| `docs/VERIFICATION.md` | Запись о проверках: что проверено, ограничения, как повторить |
| `docs/ROADMAP.md` | Отложенные планы (не декабрь 2026): открытый доступ, любая версия CorelDRAW, единый установщик «сначала зависимости, потом клиент»; открытые вопросы |
| `docs/INSTALL.md` | Пошаговая установка с нуля: зависимости, проверки, exe/npm/исходники, обновления, ошибки |
| `docs/ARCHITECTURE.md` | Гид контрибьютора: карта кода, поток конвертации, GUI/AUMID, updater, лаунчер, npm-обёртка, тесты |
| `docs/MEDIA.md` | Скриншоты/social preview, как сняты, обновление и alt-тексты |
| `PUBLISHING.md` | Чек-лист релиза/публикации: версии, проверки, тег/Release, npm publish web-auth/OTP, проверка |
| `docs/assets/` | Скриншоты GUI (`cdrdsave-overview-dark.png`, `cdrdsave-ready-dark.png`) и социальный превью (`cdrdsave-social.png`) |
| `.github/` | Формы issue и шаблон pull request |
| `README.md`, `CHANGELOG.md`, `VERSION.txt`, `LICENSE`, `CREDITS.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | Документация и правила проекта |

## Планы

Отложено на период после декабря 2026 (пока не начато): открытый доступ для всех через GitHub/npm, поддержка любой установленной версии CorelDRAW и единый централизованный установщик, который сначала ставит нужные зависимости, затем клиент. Подробности и открытые вопросы — в [docs/ROADMAP.md](docs/ROADMAP.md).

## Участие, авторство, лицензия

- **Участие:** см. [CONTRIBUTING.md](CONTRIBUTING.md); об ошибках и идеях — через GitHub Issues. Соблюдайте [Кодекс поведения](CODE_OF_CONDUCT.md).
- **Совместная работа:** репозиторий публичный и открыт для контрибьюторов; прочитайте [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), возьмите задачу с меткой `good first issue` или `help wanted` либо создайте issue. Не публикуйте секреты и конфиденциальные CDR-файлы.
- **Безопасность:** [SECURITY.md](SECURITY.md) — локальная поверхность, сеть обновлений и приватный порядок сообщения об уязвимостях.
- **ИИ-ассистент:** проект разработан с помощью **DeepSeek V4.1 Flash 1214** — подробности и сторонние компоненты в [CREDITS.md](CREDITS.md).
- **Лицензия:** [MIT](LICENSE).
- **Источник истины версии:** `VERSION.txt`; синхронизируйте `package.json`, [CHANGELOG.md](CHANGELOG.md), `README.md` и бейдж версии.
- **Статус:** версия **0.2.2** (23.12.2026), публичный репозиторий `sunpole/cdrDSave`, ветка `main`; npm `cdrdsave@0.2.2` опубликован.

**Контакты:** GitHub Issues этого репозитория · Telegram [@SunPole](https://t.me/SunPole) · Владелец [@sunpole](https://github.com/sunpole)

## Другие проекты sunpole

| Проект | Что делает |
|---|---|
| [Model Health](https://github.com/sunpole/opencode-model-health) | Здоровье, цены и доступность моделей в боковой панели OpenCode Desktop |
| [Go Usage Pin](https://github.com/sunpole/opencode-go-usage-pin) | Закреплённые лимиты OpenCode Go (5 ч / неделя / месяц) с точными алертами |
| [AB Lab](https://github.com/sunpole/opencode-ab-lab) | A/B-замер плагинов оптимизации OpenCode на реальных проектах |
| [Prompt Fixer](https://github.com/sunpole/opencode-prompt-fixer) | Проверка русских промптов (опечатки, раскладка, пунктуация) перед отправкой |
