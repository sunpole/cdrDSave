# cdrDSave

[![version](https://img.shields.io/badge/version-0.1.0-blue.svg)](VERSION.txt)
[![license: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![tests](https://img.shields.io/badge/tests-8%2F8-brightgreen)](docs/VERIFICATION.md)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/platform-Windows-0078D6?logo=windows&logoColor=white)](#requirements)
[![CorelDRAW 25](https://img.shields.io/badge/CorelDRAW-2024%20(v25)-E4404F)](#requirements)
[![Telegram](https://img.shields.io/badge/Telegram-@SunPole-26A5E4?logo=telegram&logoColor=white)](https://t.me/SunPole)

**A local Windows utility + dark Tkinter GUI that re-saves CorelDRAW CDR 27+ files into older CDR versions (24 / 19 / 16 / …)
using the CorelDRAW 2024 (v25) already installed on the same PC — no CorelDRAW 27+ required.**

It substitutes only the format-version markers in a temporary copy of the CDR, opens that copy in CorelDRAW 25 through COM, saves it
with CorelDRAW's own Save As (verified versions: 24, 19, 16), and reopens the result to confirm it loads. The original file is never
modified. The GUI runs without a console window, shows deterministic progress 0–100% driven by real stages, displays actual elapsed
time, and keeps the last 10 opened files in a sidebar.

**Status:** private repository, version 0.1.0, MIT License. Checks on 2026-12-23: unit tests **8/8 PASS**;
`python -m py_compile cdrdsave.py cdrdsave_gui.pyw` OK; CLI `SUMMIT_240х330х100.cdr` v27.3 → **v24** and → **v16** PASS
(each output reopened in CorelDRAW 25); GUI scenario test **8 groups PASS** (v19, deterministic 0→100%, ~10.8 s cold start);
shortcut via `pythonw.exe` PASS. Independent acceptance, 125–150% scaling, and a controlled CorelDRAW failure are **UNKNOWN**.
See [docs/VERIFICATION.md](docs/VERIFICATION.md) for details and how to repeat the checks.

> CorelDRAW is a trademark of Corel Corporation / Alludo. This is an unofficial community tool, not affiliated with or endorsed by Corel.

![cdrDSave GUI after saving a CDR v27 file to version 19 in CorelDRAW 25](docs/assets/cdrdsave-overview-dark.png)

*cdrDSave after saving `SUMMIT_240х330х100.cdr` (v27.3) to CDR 19 through the installed CorelDRAW 25: real progress at 100%, 10.8 s elapsed, 10 recent files in the sidebar.*

## Why use it

- **Open a v27+ CDR on a PC that only has CorelDRAW 2024 (v25).** The utility works around the "file is newer than the application" check
  for files whose contents CorelDRAW 25 can read, then saves them in older formats (24 / 19 / 16 / …) using CorelDRAW's own Save As.
- **Local and dependency-free.** Python standard library + Tkinter only; no pip packages, no network calls, no telemetry, no GitHub Actions.
  CorelDRAW runs on the same machine and the output is checked by reopening it.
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
- No other runtime dependencies.

### 1. Get the project and create a shortcut

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
./scripts/install.ps1
```

The install script checks Python 3.10+, `pythonw.exe`, and the `CorelDRAW.Application.25` COM registration, then creates
`%USERPROFILE%\Tools\cdrDSave.lnk`. It does **not** copy files, change PATH, or need administrator rights.
Use `-ShortcutPath <path>` to place the shortcut elsewhere, for example on the Desktop:

```powershell
./scripts/install.ps1 -ShortcutPath "$env:USERPROFILE\Desktop\cdrDSave.lnk"
```

Start the shortcut to open cdrDSave without a console window. You can also run the GUI directly:

```powershell
pythonw cdrdsave_gui.pyw
```

### 2. Use the GUI

1. Choose the source CDR with **«Выбрать…»** (the detected version, e.g. `v27.0`, appears next to the file name).
2. Pick the target version tile **24 / 19 / 16**, or open **«Другая версия ▾»** for 25–11.
3. The output path is filled automatically (`<name>_v<version>.cdr` next to the source); press **«Обзор…»** to choose another folder,
   or **«Рядом с исходником»** to return to the default.
4. Press **«Пересохранить в CDR N»**. The progress bar shows 0–100% by real stages and actual elapsed time; the finished file is
   reopened in CorelDRAW 25 for verification. **«Показать в папке»** opens Explorer with the result selected.
5. Recent files are kept in the right sidebar (up to 10; click to reopen; missing files are marked; **«Очистить историю»** clears the list
   after confirmation). The **«Журнал»** button opens the technical log in a separate window.

### 3. Use the CLI

```powershell
python cdrdsave.py "C:\path\file.cdr" 24
python cdrdsave.py "C:\path\file.cdr" 19
python cdrdsave.py "C:\path\file.cdr" 16 -o "C:\path\out.cdr"
```

By default the CLI writes `<name>_v<version>.cdr` next to the source. Existing output is not overwritten without `--force`.
The same real-stage progress is printed to the console as `[ 24%] Открываю документ в CorelDRAW 25` and so on.

## Features

- **Version selector:** primary tiles 24 / 19 / 16 (checked on this PC) and a dark dropdown menu for the other target versions 25–11.
- **Deterministic progress and time:** real callbacks from the engine stages (`1→3→4…18→20→24→40→44→80→96→100`), an elapsed timer
  updated every 100 ms, a green 100% bar on success, and a red bar at the current stage on failure.
- **Recent files:** up to 10 paths with CDR badges, missing-file highlighting, empty state, and confirmed history clearing.
  Stored only locally in `%APPDATA%\cdrdsave\settings.json` (paths and last target version; no document contents).
- **Journal:** separate dark window with technical steps and paths (no artwork or text content).
- **Accessibility and keyboard:** focusable buttons, version tiles and recent rows; Return/Space activate tiles and rows;
  selected tile has a `✓` mark; normal text contrast is at least 4.5:1 (white on the primary button 5.06:1, hover 4.76:1).
- **Safe defaults:** source is never overwritten; the switchable output path is explicit; a missing or malformed file fails early
  with a clear message; CorelDRAW modal windows are reported as a timeout instead of hanging the GUI.
- **No runtime dependencies, no network, no telemetry, no GitHub Actions.**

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
- **Not verified:** independent acceptance, Windows 10, display scaling 125–150%, and a controlled CorelDRAW failure. See
  [docs/VERIFICATION.md](docs/VERIFICATION.md).
- **Supported app version:** CorelDRAW 2024 (v25) only. For another installed CorelDRAW version, change the `VIA_*` constants in
  `cdrdsave.py`, review `POWERSHELL_SCRIPT`, and retest. Keep CorelDRAW free of modal dialogs (for example font substitution) while a
  conversion runs; a modal dialog can make the automation wait until timeout.
- **No bundled fonts or CorelDRAW components.** The interface uses Segoe UI Variable shipped with Windows 11 and falls back to Segoe UI.

## Development and tests

Unit tests use synthetic ZIP/RIFF data and do not need CorelDRAW:

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
python -m unittest discover -s tests -v
python -m py_compile cdrdsave.py cdrdsave_gui.pyw
```

Current local result: **8/8 unit tests PASS**; `py_compile` OK. Full conversion checks require CorelDRAW 25 on the same PC:

```powershell
python cdrdsave.py "C:\path\sample_v27.cdr" 24 -o "C:\path\out_v24.cdr"
pythonw cdrdsave_gui.pyw
```

The GUI and engine were additionally verified visually and with an 8-group scenario test; details, evidence, and repeat instructions are
in [docs/VERIFICATION.md](docs/VERIFICATION.md). GitHub Actions are intentionally not used; run checks locally.

## Project layout

| Path | Purpose |
|---|---|
| `cdrdsave.py` | Engine and CLI: ZIP/RIFF version patching, CorelDRAW 25 COM automation through PowerShell, real-stage progress, validation |
| `cdrdsave_gui.pyw` | Dark Tkinter GUI for `pythonw.exe`: source/output cards, version tiles and menu, deterministic progress, recent files, journal |
| `assets/` | Application icon (`app.ico`, `app-40.png`, `app-64.png`) and interface icons |
| `tests/test_cdrdsave.py` | Unit tests on synthetic RIFF/ZIP data (8 tests, no CorelDRAW needed) |
| `scripts/install.ps1` | Local shortcut installer/remover with Python and CorelDRAW COM checks |
| `docs/VERIFICATION.md` | Verification record: what was checked, limits, how to repeat |
| `docs/assets/` | GUI screenshots (`cdrdsave-overview-dark.png`, `cdrdsave-ready-dark.png`) and social preview (`cdrdsave-social.png`) |
| `.github/` | Issue forms and pull request template |
| `README.md`, `CHANGELOG.md`, `VERSION.txt`, `LICENSE`, `CREDITS.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | Documentation and project policies |

## Contributing, credits, license

- **Contributing:** see [CONTRIBUTING.md](CONTRIBUTING.md); bugs and ideas via GitHub Issues. Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
- **Security:** see [SECURITY.md](SECURITY.md) for the local-only surface and private reporting.
- **AI disclosure:** developed with **DeepSeek V4.1 Flash 1214** — see [CREDITS.md](CREDITS.md) for details and third-party credits.
- **License:** [MIT](LICENSE).
- **Version source of truth:** `VERSION.txt`; keep [CHANGELOG.md](CHANGELOG.md), `README.md`, and the version badge in sync.
- **Status:** version **0.1.0** (2026-12-23), private repository `sunpole/cdrDSave`, branch `main`.

**Contacts:** GitHub Issues in this repository · Telegram [@SunPole](https://t.me/SunPole) · Maintainer [@sunpole](https://github.com/sunpole)

---

# cdrDSave (русский)

**Локальная Windows-утилита с тёмной Tkinter-оболочкой: пересохраняет CDR 27+ в старые версии (24 / 19 / 16 / …) через установленный
на том же ПК CorelDRAW 2024 (v25) — без CorelDRAW 27+.**

Во временной копии CDR подменяются только маркеры версии; копия открывается в CorelDRAW 25 по COM, сохраняется штатным
`Save As` в выбранную старую версию и повторно открывается для проверки. Оригинал не изменяется. Оболочка запускается без окна
консоли, показывает детерминированный прогресс 0–100% по реальным этапам и фактическое время, хранит последние 10 открытых файлов.

**Статус:** приватный репозиторий, версия 0.1.0, лицензия MIT. Проверки 23.12.2026: модульные тесты **8/8 PASS**;
`py_compile` OK; CLI `SUMMIT_240х330х100.cdr` v27.3 → **v24** и → **v16** PASS (результаты открыты в CorelDRAW 25);
GUI-сценарий **8 групп PASS** (v19, прогресс 0→100%, холодный старт ~10,8 с); запуск ярлыка через `pythonw.exe` PASS.
Независимая приёмка, масштаб 125–150% и контролируемый отказ CorelDRAW — **UNKNOWN**. Подробности — в [docs/VERIFICATION.md](docs/VERIFICATION.md).

![Интерфейс cdrDSave после сохранения CDR v27 в версию 19 через CorelDRAW 25](docs/assets/cdrdsave-overview-dark.png)

*cdrDSave после сохранения `SUMMIT_240х330х100.cdr` (v27.3) в CDR 19: прогресс 100%, 10,8 с, 10 последних файлов.*

## Зачем

- **Открыть CDR 27+ там, где установлен только CorelDRAW 2024 (v25).** Утилита обходит проверку «файл новее программы» для документов,
  которые CorelDRAW 25 способен прочитать, и сохраняет их в старые форматы (24 / 19 / 16 / …) штатным `Save As`.
- **Локально и без зависимостей.** Только стандартная библиотека Python + Tkinter; никаких pip-пакетов, сети, телеметрии и GitHub Actions.
- **Честный детерминированный прогресс.** 0–100% по реальным этапам: проверка файла → временная копия → открытие в CorelDRAW 25 →
  сохранение → проверка; рядом процент, текст этапа и фактическое время. «Бесконечного» индикатора нет.
- **Удобно на каждый день.** Тёмный интерфейс в духе профессиональных графических редакторов, плитки версий 24 / 19 / 16 с отметкой `✓`
  (не только цветом), меню «Другая версия ▾» (25–11), последние 10 файлов, пометка отсутствующих, отдельное окно журнала, запуск без консоли.
- **Оригинал не трогается.** Патчится только временная копия; результат пишется в выбранное место (по умолчанию рядом с исходником,
  `<имя>_v<версия>.cdr`). Перезапись существующего результата — только после подтверждения в GUI или с `--force` в CLI.

## Быстрый старт

**Требования:** Windows 10/11, Python 3.10+ с Tkinter (проверено на Python 3.14.10, Tk 9.0.4), PowerShell 5.1+ или 7,
установленный и лицензированный **CorelDRAW 2024 (v25)** с COM-регистрацией `CorelDRAW.Application.25` (проверено на 25.2.1.313).

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
./scripts/install.ps1
```

Скрипт проверит Python 3.10+, `pythonw.exe` и COM `CorelDRAW.Application.25`, затем создаст ярлык
`%USERPROFILE%\Tools\cdrDSave.lnk`. Он не копирует файлы, не меняет PATH и не требует прав администратора. Другой путь ярлыка —
`-ShortcutPath`, например на рабочий стол: `./scripts/install.ps1 -ShortcutPath "$env:USERPROFILE\Desktop\cdrDSave.lnk"`.
Можно запускать и напрямую: `pythonw cdrdsave_gui.pyw`.

**В GUI:**

1. **«Выбрать…»** — выбрать исходный CDR (рядом с именем появится определённая версия, например `v27.0`).
2. Выбрать плитку **24 / 19 / 16** или **«Другая версия ▾»** (25–11).
3. Путь сохранения подставляется сам (`<имя>_v<версия>.cdr` рядом с исходником); **«Обзор…»** — другое место,
   **«Рядом с исходником»** — вернуть значение по умолчанию.
4. **«Пересохранить в CDR N»** — прогресс 0–100% по реальным этапам и фактическое время; готовый файл проверяется повторным открытием
   в CorelDRAW 25. **«Показать в папке»** открывает Проводник с выделенным результатом.
5. Справа — последние 10 файлов (нажатие открывает снова, отсутствующие помечаются, **«Очистить историю»** спрашивает подтверждение).
   **«Журнал»** открывает технические шаги в отдельном окне.

**CLI:**

```powershell
python cdrdsave.py "C:\path\file.cdr" 24
python cdrdsave.py "C:\path\file.cdr" 19
python cdrdsave.py "C:\path\file.cdr" 16 -o "C:\path\out.cdr"
```

По умолчанию результат пишется рядом с исходником: `<имя>_v<версия>.cdr`; существующий файл не перезаписывается без `--force`.
В консоль выводятся те же реальные этапы: `[ 24%] Открываю документ в CorelDRAW 25` и т. д.

## Возможности

- Выбор версии: основные плитки **24 / 19 / 16** (проверены на этом ПК) и тёмное меню остальных версий **25–11**.
- Детерминированный прогресс и время: реальные события этапов (`1→3→4…18→20→24→40→44→80→96→100`), таймер каждые 100 мс,
  зелёная полоса 100% при успехе и красная на текущем этапе при ошибке.
- Последние файлы: до 10 путей с бейджем CDR, пометка отсутствующих, пустое состояние, очистка истории с подтверждением;
  хранятся только локально в `%APPDATA%\cdrdsave\settings.json` (пути и последняя версия; содержимое макета не пишется).
- Журнал: отдельное тёмное окно с техническими шагами и путями (без содержимого макета).
- Доступность: фокус на кнопках, плитках и строках истории; Return/Space активируют плитки и строки; выбранная плитка отмечена `✓`;
  контраст обычного текста ≥ 4,5:1 (белый на главной кнопке 5,06:1, hover 4,76:1).
- Безопасные умолчания: исходник никогда не перезаписывается; путь результата задаётся явно; ошибки и модальные окна CorelDRAW
  не подвешивают оболочку (таймаут с сообщением).
- Нет runtime-зависимостей, сети, телеметрии и GitHub Actions.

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
- **Не проверено:** независимая приёмка, Windows 10, масштаб 125–150%, контролируемый отказ CorelDRAW — см. [docs/VERIFICATION.md](docs/VERIFICATION.md).
- **Поддерживаемая версия приложения:** только CorelDRAW 2024 (v25). Для другой версии нужно изменить константы `VIA_*` в `cdrdsave.py`,
  проверить `POWERSHELL_SCRIPT` и повторить тесты. Во время пересохранения в CorelDRAW не должно быть модальных окон (например, замены
  шрифтов) — иначе автоматизация ждёт до таймаута.
- **Шрифты и компоненты CorelDRAW не поставляются.** Интерфейс использует системный Segoe UI Variable (Windows 11) с откатом на Segoe UI.

## Разработка и проверки

Модульные тесты используют синтетические ZIP/RIFF-данные и не требуют CorelDRAW:

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
python -m unittest discover -s tests -v
python -m py_compile cdrdsave.py cdrdsave_gui.pyw
```

Текущий локальный результат: **8/8 модульных тестов PASS**; `py_compile` OK. Полные проверки конвертации требуют CorelDRAW 25:

```powershell
python cdrdsave.py "C:\path\sample_v27.cdr" 24 -o "C:\path\out_v24.cdr"
pythonw cdrdsave_gui.pyw
```

Дополнительно оболочка и движок проверены визуально и сценарным GUI-тестом из 8 групп; доказательства, ограничения и инструкции
для повтора — в [docs/VERIFICATION.md](docs/VERIFICATION.md). GitHub Actions намеренно не используются — проверки запускаются локально.

## Структура проекта

| Путь | Назначение |
|---|---|
| `cdrdsave.py` | Движок и CLI: подмена маркеров версии в ZIP/RIFF, автоматизация CorelDRAW 25 по COM через PowerShell, реальный прогресс, валидация |
| `cdrdsave_gui.pyw` | Тёмная Tkinter-оболочка для `pythonw.exe`: карточки файла/сохранения, плитки и меню версий, прогресс, последние файлы, журнал |
| `assets/` | Иконка приложения (`app.ico`, `app-40.png`, `app-64.png`) и иконки интерфейса |
| `tests/test_cdrdsave.py` | Модульные тесты на синтетических RIFF/ZIP-данных (8 тестов, CorelDRAW не нужен) |
| `scripts/install.ps1` | Локальный установщик/удалятор ярлыка с проверкой Python и COM CorelDRAW |
| `docs/VERIFICATION.md` | Запись о проверках: что проверено, ограничения, как повторить |
| `docs/assets/` | Скриншоты GUI (`cdrdsave-overview-dark.png`, `cdrdsave-ready-dark.png`) и социальный превью (`cdrdsave-social.png`) |
| `.github/` | Формы issue и шаблон pull request |
| `README.md`, `CHANGELOG.md`, `VERSION.txt`, `LICENSE`, `CREDITS.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | Документация и правила проекта |

## Участие, авторство, лицензия

- **Участие:** см. [CONTRIBUTING.md](CONTRIBUTING.md); об ошибках и идеях — через GitHub Issues. Соблюдайте [Кодекс поведения](CODE_OF_CONDUCT.md).
- **Безопасность:** [SECURITY.md](SECURITY.md) — локальная поверхность и приватный порядок сообщения об уязвимостях.
- **ИИ-ассистент:** проект разработан с помощью **DeepSeek V4.1 Flash 1214** — подробности и сторонние компоненты в [CREDITS.md](CREDITS.md).
- **Лицензия:** [MIT](LICENSE).
- **Источник истины версии:** `VERSION.txt`; синхронизируйте с [CHANGELOG.md](CHANGELOG.md), `README.md` и бейджем версии.
- **Статус:** версия **0.1.0** (23.12.2026), приватный репозиторий `sunpole/cdrDSave`, ветка `main`.

**Контакты:** GitHub Issues этого репозитория · Telegram [@SunPole](https://t.me/SunPole) · Владелец [@sunpole](https://github.com/sunpole)
