# CONTINUE_HERE — 063_cdrDSave

## Состояние на 23.12.2026

- Проект: **063_cdrDSave** (`E:\!CODE_CLUB\2026\063_cdrDSave`), GitHub `sunpole/cdrDSave` (**PRIVATE**), ветка `main`;
  создан копированием локальной утилиты `C:\Users\akits\Tools\cdr-downgrade` (исходная папка и старый ярлык
  `CDR Downgrade.lnk` оставлены резервом и не удалялись).
- Версия: **0.1.0** (`VERSION.txt`), лицензия MIT (`LICENSE`), бренд `cdrDSave`.
- Код: `cdrdsave.py` (движок/CLI), `cdrdsave_gui.pyw` (тёмная Tkinter-оболочка без консоли), `assets/`.
- Оформление в стиле проектов 057–060: двуязычный `README.md` с бейджами и скриншотами, `CHANGELOG.md`, `CREDITS.md`,
  `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `.gitattributes`, `.github/` (issue forms + PR template),
  `docs/VERIFICATION.md`, `docs/assets/` (2 скриншота + `cdrdsave-social.png`), `scripts/install.ps1`, `tests/test_cdrdsave.py`.
- Проверки 23.12.2026:
  - `python -m unittest discover -s tests -v` — **8/8 PASS** (синтетические RIFF/ZIP, CorelDRAW не нужен);
  - `python -m py_compile cdrdsave.py cdrdsave_gui.pyw` — OK;
  - CLI: `SUMMIT_240х330х100.cdr` v27.3 → **v24** (24 751 Б) и → **v16** (22 876 Б) — PASS, 1 страница / 27 объектов,
    результаты повторно открыты в CorelDRAW 25; прогресс 1→100 монотонен;
  - GUI-сценарий: 8 групп PASS, включая v19 (0→100%, ~10,8 с холодный старт), 10 последних файлов, журнал;
  - `scripts/install.ps1 -ShortcutPath <temp>` — PASS (ярлык создан, проверены Python 3.10+, `pythonw.exe`, COM `CorelDRAW.Application.25`);
  - README-ссылки и YAML-шаблоны `.github/` провалидированы; в README нет пользовательских путей;
  - скриншоты сняты на демо-файлах в локальной папке `demo/` (в `.gitignore`, в репозиторий не входит).
- Рабочий ярлык пользователя: `C:\Users\akits\Tools\cdrDSave.lnk` (запускает `cdrdsave_gui.pyw` через `pythonw.exe`).
- Настройки/история: `%APPDATA%\cdrdsave\settings.json` (только пути и последняя версия; для изоляции —
  env `CDRDSAVE_SETTINGS` или `CDR_DOWNGRADE_SETTINGS`).
- Регистрация: `AI\docs\PROJECTS.md` (строка 063, следующий свободный — 064), `AI\docs\MIGRATION_MAP.md`,
  `AI\docs\ACTIVE_WORK.md`; отчёт uMigration — `docs/NEW_PROJECT_063_CDRDSAVE_2026-12-23.md` (PR #23);
  uDesign CASE-0010 / ERR-114–115 (PR #18), uAIMap note `2026-12-23-cdrdsave.md` (PR #6).

## Что осталось / ограничения

- Независимая приёмка, Windows 10, масштаб 125–150%, контролируемый отказ CorelDRAW и сложные многостраничные/эффектные
  макеты v27+ — **UNKNOWN**; подмена версии неофициальна.
- Репозиторий **PRIVATE**; перевод в PUBLIC — только по решению владельца.
- Старые `C:\Users\akits\Tools\cdr-downgrade` и `CDR Downgrade.lnk` — резерв; архивация/удаление только по протоколу.
- PR #23 (uMigration), #18 (uDesign), #6 (uAIMap) открыты и не слиты — нужны просмотр/слияние владельцем.
