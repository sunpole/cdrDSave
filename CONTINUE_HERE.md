# CONTINUE_HERE — 063_cdrDSave

## Состояние на 23.12.2026

- Проект: **063_cdrDSave** (`E:\!CODE_CLUB\2026\063_cdrDSave`), GitHub `sunpole/cdrDSave` (**PRIVATE**), ветка `main`;
  исходная локальная папка `C:\Users\akits\Tools\cdr-downgrade` и старый ярлык `CDR Downgrade.lnk` оставлены резервом и не удалялись.
- Версия: **0.2.0** (`VERSION.txt`, `package.json`), лицензия MIT (`LICENSE`), бренд `cdrDSave`.
- **Структура (скрипты убраны из корня):**
  - `cdrDSave.exe` (в корне) — C# WinExe-запускатор (~36 КБ, SHA-256 `218EC14943A5D69E8CE84D0F1B4C83894067918DFDE988C9B5258F8FA6C4463E`), исходник `scripts/launcher/Program.cs`, сборка `scripts/build-launcher.ps1`.
  - `src/cdrdsave.py` — движок/CLI; `src/cdrdsave_update.py` — обновления (GitHub git / npm, GUI + CLI); `gui/cdrdsave_gui.pyw` — тёмная Tkinter-оболочка; `bin/cdrdsave.mjs` — npm CLI-обёртка (Node ESM, только встроенные модули).
  - `package.json` — npm-пакет **`cdrdsave@0.2.0`** (`"bin": {"cdrdsave": "bin/cdrdsave.mjs"}`, `"os": ["win32"]`, Node >=18, 27 файлов в tarball, без runtime-зависимостей).
  - `scripts/install.ps1` — проверяет Python 3.10+/COM `CorelDRAW.Application.25`, создаёт ярлык на `cdrDSave.exe`; `tests/test_cdrdsave.py` — **10 тестов**; `docs/VERIFICATION.md`, `docs/assets/*` (скриншоты пересняты с кнопкой «Обновления», 15,3 с; social preview обновлён).
  - В корне остались только запускатор, конфиги, документация и папки; `demo/` и `__pycache__/` — локальные, в `.gitignore`.
- **Обновления:** кнопка «Обновления» в GUI, `cdrDSave.exe --update`, `python src\cdrdsave_update.py --check|--apply|--json|--gui`, `cdrdsave update [--check]`.
  - git-клон: `fetch origin refs/heads/main:refs/remotes/origin/main`, при чистом дереве `merge --ff-only origin/main`; dirty → `can_apply=false`, diverged → `blocked`; без force/reset.
  - npm-установка (`node_modules\cdrdsave`): `npm view cdrdsave version` → при новой версии `npm install -g cdrdsave@latest`.
  - ручная копия: только ссылка GitHub Releases. Сеть только по явному вызову; токены не читаются/не хранятся.
- **npm-публикация:** `npm whoami` = `sunpole`, имя `cdrdsave` свободно; `npm publish` (27 файлов, 505,7 КБ, shasum `1e8ed3d7…`) остановлен **EOTP** — нужно подтверждение одноразового пароля в браузере владельцем. До публикации:
  - `npm install -g github:sunpole/cdrDSave` — **PASS**, установлено глобально в `C:\Users\akits\AppData\Roaming\npm` (шим `cdrdsave.cmd`), `cdrdsave --version` → `cdrDSave 0.2.0`;
  - `cdrdsave update --check` → npm-канал `E404` (пакет ещё не опубликован) — ожидаемо;
  - установка tarball в чистый префикс и `cdrdsave convert ... 24` — PASS (24 740 Б, 1 страница, 27 объектов).
- **Проверки 23.12.2026:**
  - `python -m unittest discover -s tests -v` — **10/10 PASS**; `py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` — OK; `node --check bin\cdrdsave.mjs` — OK; YAML/README links — PASS;
  - `cdrDSave.exe` → GUI через `pythonw.exe` без консоли — PASS; `cdrDSave.exe --update` → окно «Обновления — cdrDSave» (тёмная тема, `up_to_date`) — PASS; `--version`/`--help` — окна сообщений появляются;
  - updater git: на `b5bf587` `--check`/`--apply` → `up_to_date` 0.2.0; на локальном тестовом remote — `update_available` (0.2.0 → 0.2.1, код 10) → `--apply` fast-forward (код 0);
  - CLI через npm-шим — PASS (v24 24 740 Б); Python CLI v16 — PASS (22 876 Б); GUI-сценарий 8 групп PASS;
  - `scripts/install.ps1 -ShortcutPath <temp>` — PASS (цель `cdrDSave.exe`); GitHub Actions не используются, секреты не затрагивались.
- **Ярлык пользователя:** `C:\Users\akits\Tools\cdrDSave.lnk` (создан ранее; ведёт на `cdrDSave.exe`/старый вариант; после обновления install.ps1 новый вызов укажет на exe).
- **Регистрация/базы:** `AI\docs\PROJECTS.md` (063, 30→36 файлов, версия 0.2.0, следующий свободный — 064), `AI\docs\MIGRATION_MAP.md`, `AI\docs\ACTIVE_WORK.md`; PR #23 (uMigration), #18 (uDesign), #6 (uAIMap) — открыты, не слиты; при обновлении коммитить/пушить в их ветки.

## Что осталось / ограничения

- **Требует действия владельца:** подтвердить OTP/вход в npm и выполнить `npm publish` (или дать знать, когда можно повторить), затем проверить `npm view cdrdsave version`, `npm install -g cdrdsave@0.2.0`, `cdrdsave update --check` (npm-канал → `up_to_date`). После этого обновить бейдж README на npmjs и запись в CHANGELOG/VERIFICATION.
- **UNKNOWN:** независимая приёмка, Windows 10, масштаб 125–150%, контролируемый отказ CorelDRAW, сложные многостраничные/эффектные макеты v27+; применение обновления из реального нового релиза GitHub/npm; ветка `install.ps1 -Uninstall` не запускалась (протокол удаления); запускатор не подписан.
- **WARN:** подмена версии неофициальна; запускатор требует Python 3.10+ и CorelDRAW 25; npm-канал у npm-установки пока E404 до публикации.
- Репозиторий **PRIVATE**; перевод в PUBLIC — только по решению владельца. Старые `Tools\cdr-downgrade` и `CDR Downgrade.lnk` — резерв. PR #23/#18/#6 не сливать без решения владельца.
