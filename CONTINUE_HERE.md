# CONTINUE_HERE — 063_cdrDSave

## Состояние на 23.12.2026 (версия 0.2.1)

- Проект: **063_cdrDSave** (`E:\!CODE_CLUB\2026\063_cdrDSave`), GitHub `sunpole/cdrDSave` (**PRIVATE**), ветка `main`.
  Старые `C:\Users\akits\Tools\cdr-downgrade` и `CDR Downgrade.lnk` — резерв, не удалялись.
- Версия **0.2.1** (`VERSION.txt`, `package.json`), лицензия MIT, бренд `cdrDSave`.
- **Иконка:** уникальная — синий скруглённый квадрат, белая страница CDR с загнутым углом и надписью `CDR`, синий бейдж сохранения.
  Заменила универсальную синюю стрелку вниз из 0.1.0 (совпадала/была похожа на иконку старой программы для библиотеки видео).
  `assets/app.ico` 44 556 Б (9 размеров 16–256, SHA-256 `0CD6EA324D5E1C8275B86197C8D0DC360B75BA1F8F7A86B075B837771CC85D1C`),
  `app-40.png` 3 327 Б, `app-64.png` 6 210 Б.
- **Корень:** только `cdrDSave.exe` (53 760 Б, SHA-256 `6015FC827E81D6384FE7F075217518375DBE88B66C2ABCA329E7A82417A48691`; C# WinExe: GUI через `pythonw.exe` без консоли, `--update` — окно обновлений, `--version`/`--help`; исходник `scripts/launcher/Program.cs`, сборка `scripts/build-launcher.ps1`), `package.json`, документация, папки. Скрипты глубже:
  - `src/cdrdsave.py` — движок/CLI; `src/cdrdsave_update.py` — обновления (git fast-forward GitHub / npm / ссылка; сеть только по явному действию, токены не хранятся);
  - `gui/cdrdsave_gui.pyw` — тёмная Tkinter-оболочка (прогресс 0–100%, 10 файлов, журнал, кнопка «Обновления»);
  - `bin/cdrdsave.mjs` — npm CLI (`cdrdsave`, `convert`, `update`, `--version`, `--help`; Node >=18, только встроенные модули);
  - `scripts/install.ps1` — ярлык `C:\Users\akits\Tools\cdrDSave.lnk` → `cdrDSave.exe` (пересоздан);
  - `tests/test_cdrdsave.py` — 10 тестов; `demo/` и `__pycache__/` — локальные, в `.gitignore`.
- **npm:** `cdrdsave@0.2.1` подготовлен (27 файлов, tarball 588 752 Б; `npm whoami` = `sunpole`, имя свободно).
  `npm publish` 0.2.0 остановлен **EOTP** — нужно подтверждение одноразового пароля владельцем; для 0.2.1 публикация не повторялась до подтверждения.
  До публикации работает `npm install -g github:sunpole/cdrDSave` — PASS, глобально установлено/обновлено в
  `C:\Users\akits\AppData\Roaming\npm` (`cdrdsave.cmd`), `cdrdsave --version` → `cdrDSave 0.2.1`; npm-канал у npm-установки возвращает E404.
  После публикации проверить `npm view cdrdsave version` → 0.2.1, `npm install -g cdrdsave@0.2.1`, `cdrdsave update --check` → `up_to_date`,
  обновить npm-бейдж README на npmjs и запись в CHANGELOG/VERIFICATION.
- **Проверки 23.12.2026:**
  - `python -m unittest discover -s tests -v` — **10/10 PASS**; `py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` — OK; `node --check bin\cdrdsave.mjs` — OK; README links/YAML — PASS;
  - `scripts/build-launcher.ps1` — PASS; `cdrDSave.exe` GUI (новая иконка в заголовке/шапке) и `--update` (окно «Обновления — cdrDSave») — PASS; `--version`/`--help` — окна сообщений; ICO 16–256 — OK;
  - GUI-сценарий 8 групп PASS (v19, 0→100%, 10 файлов, журнал); новые скриншоты: 10,5 с, новая иконка; social preview обновлён;
  - CLI через npm-шим v24 — PASS (24 740 Б, 1 страница, 27 объектов, повторное открытие); Python CLI v16 — PASS (22 876 Б);
  - updater git `--check`/`--apply` → `up_to_date` 0.2.1; локальный тестовый remote — `update_available` 0.2.0→0.2.1 (код 10) → `--apply` fast-forward (код 0); npm до публикации — E404;
  - тарболл 0.2.0 в чистый префикс и `cdrdsave --version`/`--help`/`convert` — PASS; `scripts/install.ps1 -ShortcutPath <temp>` — PASS;
  - GitHub: `main` = `origin/main` (финальный docs-коммит), 36 файлов, тег/релиз `v0.2.1` на `ccd5fb4` (asset `cdrDSave.exe` 53 760 Б, digest sha256 `6015fc82…a48691`); GitHub Actions не используются, секреты не затрагивались.
- **Базы/реестры:** `PROJECTS.md` (063, 36 файлов, версия 0.2.1, следующий свободный — 064), `MIGRATION_MAP.md`, `ACTIVE_WORK.md`;
  PR #23 (uMigration), #18 (uDesign), #6 (uAIMap) обновлены и открыты (не сливать без решения владельца).

## Что осталось / ограничения

- **Требует действия владельца:** подтвердить OTP/вход в npm и выполнить `npm publish` (или сообщить, когда можно повторить), затем проверить registry-установку и npm-канал обновлений.
- **UNKNOWN:** независимая приёмка, Windows 10, масштаб 125–150%, контролируемый отказ CorelDRAW, сложные многостраничные/эффектные макеты v27+; применение обновления из реального нового релиза; публикация npm (EOTP) и пост-публикационный npm-канал.
- **WARN:** подмена версии неофициальна; запускатор не подписан и требует Python 3.10+ и CorelDRAW 25; npm-канал у npm-установки пока E404; ветка `install.ps1 -Uninstall` не запускалась (протокол удаления).
- Репозиторий **PRIVATE**; перевод в PUBLIC — только по решению владельца.
