# CONTINUE_HERE — 063_cdrDSave

## Состояние на 23.12.2026 (версия 0.2.2, репозиторий публичный, npm опубликован)

- Проект: **063_cdrDSave** (`C:\Tools\063_cdrDSave`), GitHub `sunpole/cdrDSave` — **PUBLIC**, ветка `main`.
  Старые `%USERPROFILE%\Tools\cdr-downgrade` и `CDR Downgrade.lnk` — резерв, не удалялись.
- Версия **0.2.2** (`VERSION.txt`, `package.json`), лицензия MIT, бренд `cdrDSave`.
- **Публичный доступ (23.12.2026):**
  - репозиторий переведён в **PUBLIC** после аудита (токенов/секретов в 37 отслеживаемых файлах нет; личные пути в документации заменены на `%USERPROFILE%`, `C:\Tools\063_cdrDSave`, `<temp>`); анонимный `git ls-remote https://github.com/sunpole/cdrDSave.git` работает; включено private vulnerability reporting;
  - npm-пакет **`cdrdsave@0.2.2` опубликован** (web-auth/OTP, интерактивное окно PowerShell): `latest` = 0.2.2, 27 файлов, 590,4 КБ packed / 772,7 КБ unpacked, shasum `374b7badb833ee06d012268066375f6592e672c6`; в registry есть служебный stub `0.0.0-stage` (placeholder, не рабочая версия; latest = 0.2.2);
  - из registry проверено: `npm install -g cdrdsave@0.2.2` — PASS, `cdrdsave --version` → `cdrDSave 0.2.2`, `cdrdsave update --check` → канал npm, `up_to_date` 0.2.2 (код 0);
  - в истории коммитов остаются email автора `akitsatnafiya@gmail.com` и старые пути (история не переписывалась).
- **Иконка и панель задач:** уникальная иконка CDR (страница CDR + бейдж сохранения; `assets/app.ico` 44 556 Б, 9 размеров, SHA-256 `0CD6EA32…85D1C`). В 0.2.2 добавлен явный AppUserModelID (`Sunpole.cdrDSave` для GUI, `Sunpole.cdrDSave.Updater` для окна обновлений) — Windows больше не группирует `pythonw.exe` под чужим закреплённым ярлыком с розовой play-иконкой; проверено снимком панели задач (отдельные синие иконки CDR у GUI и окна обновлений).
- **Корень:** только `cdrDSave.exe` (53 760 Б, SHA-256 `6015FC827E81D6384FE7F075217518375DBE88B66C2ABCA329E7A82417A48691`; C# WinExe: GUI через `pythonw.exe` без консоли, `--update`, `--version`/`--help`; исходник `scripts/launcher/Program.cs`, сборка `scripts/build-launcher.ps1`), `package.json`, документация, папки. Скрипты глубже:
  - `src/cdrdsave.py` — движок/CLI; `src/cdrdsave_update.py` — обновления (git fast-forward публичного GitHub / npm / ссылка; сеть только по явному действию, токены не хранятся);
  - `gui/cdrdsave_gui.pyw` — тёмная Tkinter-оболочка (прогресс 0–100%, 10 файлов, журнал, кнопка «Обновления», AUMID);
  - `bin/cdrdsave.mjs` — npm CLI (`cdrdsave`, `convert`, `update`, `--version`, `--help`; Node >=18, только встроенные модули);
  - `scripts/install.ps1` — ярлык `%USERPROFILE%\Tools\cdrDSave.lnk` → `cdrDSave.exe`; локальный ярлык на рабочем столе также создан;
  - `tests/test_cdrdsave.py` — 10 тестов; `docs/ROADMAP.md` — отложенные планы; `demo/` и `__pycache__/` — локальные, в `.gitignore`.
- **Проверки 23.12.2026:**
  - `python -m unittest discover -s tests -v` — **10/10 PASS**; `py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` — OK; `node --check bin\cdrdsave.mjs` — OK; README links/YAML — PASS;
  - панель задач: синие иконки CDR у GUI и окна обновлений (проверено снимком); GUI-сценарий 8 групп PASS; скриншоты 0.2.1 актуальны (10,5 с, новая иконка);
  - CLI через npm-шим v24 — PASS (24 740 Б, 1 страница, 27 объектов, повторное открытие); Python CLI v16 — PASS (22 876 Б);
  - updater git `up_to_date` 0.2.2; локальный тестовый remote `update_available` → `--apply` PASS; npm-канал после публикации — `up_to_date` 0.2.2;
  - GitHub Actions не используются; секреты не затрагивались.
- **Совместная работа и документация:** добавлены `docs/INSTALL.md`, `docs/ARCHITECTURE.md`, `docs/MEDIA.md`, `PUBLISHING.md`; расширен `CONTRIBUTING.md` (quick start, архитектура, порядок PR, метки `good first issue`/`help wanted`); README (EN/RU) дополнен ссылками, разделом участия и таблицей других проектов sunpole; GitHub homepage/topics обновлены. Опубликованный npm 0.2.2 содержит 27 файлов; новые docs/PUBLISHING включить в `package.json → files` при следующем релизе.
- **Отложенные планы:** `docs/ROADMAP.md` — после декабря 2026, по отдельному решению владельца: поддержка любой установленной версии CorelDRAW, единый централизованный установщик «сначала зависимости, потом клиент», winget/автономный клиент, подпись, опциональная чистка внутренних заметок/истории. Направление «публичный доступ» в основном выполнено (GitHub PUBLIC, npm 0.2.2 опубликован).
- **Базы/реестры:** `PROJECTS.md` (063, 37 файлов, версия 0.2.2, PUBLIC, npm 0.2.2, следующий свободный — 064), `MIGRATION_MAP.md`, `ACTIVE_WORK.md`; PR #23 (uMigration), #18 (uDesign), #6 (uAIMap) открыты (не сливать без решения владельца).

## Что осталось / ограничения

- **UNKNOWN:** независимая приёмка, Windows 10, масштаб 125–150%, контролируемый отказ CorelDRAW, сложные многостраничные/эффектные макеты v27+; применение обновления из реального нового релиза GitHub/npm (логика проверена: git — на локальном remote, npm — `up_to_date`).
- **WARN:** подмена версии неофициальна; запускатор не подписан и требует Python 3.10+ и CorelDRAW 25; ветка `install.ps1 -Uninstall` не запускалась (протокол удаления); в git-истории остаются email автора и старые локальные пути.
- **Отложено:** работы из `docs/ROADMAP.md` (кроме выполненного публичного доступа) — **не в декабре 2026**.
