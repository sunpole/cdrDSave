# Changelog cdrDSave

> Проект разработан с помощью ИИ: **DeepSeek V4.1 Flash 1214** (усилие для этой сессии не зафиксировано). Подробности — в [CREDITS.md](CREDITS.md).

## 0.2.2 — 2026-12-23

### Публикация (23.12.2026)

- **Репозиторий `sunpole/cdrDSave` переведён в PUBLIC** после аудита: токенов/секретов в отслеживаемых файлах не найдено, личные пути в документации заменены на `%USERPROFILE%` / `C:\Tools\063_cdrDSave` / `<temp>`; анонимный `git ls-remote https://github.com/sunpole/cdrDSave.git` PASS; включено GitHub private vulnerability reporting.
- **npm `cdrdsave@0.2.2` опубликован** (web-auth/OTP через видимое окно PowerShell: `npm login --auth-type=web` + `npm publish --access public`): `latest` = 0.2.2, 27 файлов, 590,4 КБ packed / 772,7 КБ unpacked, shasum `374b7badb833ee06d012268066375f6592e672c6`. Registry при первой публикации создал служебный stub `0.0.0-stage` (не является рабочей версией; `latest` = 0.2.2).
- **Проверено из registry:** `npm install -g cdrdsave@0.2.2` — PASS (глобально в `%USERPROFILE%\AppData\Roaming\npm`), `cdrdsave --version` → `cdrDSave 0.2.2`, `cdrdsave update --check` → канал npm, `up_to_date` 0.2.2 (код 0).
- **Публичный доступ:** GitHub repo PUBLIC (`isPrivate=false`, анонимный GitHub API 200); npm-пакет публичный. Секреты не затрагивались.

### Исправлено

- **Панель задач Windows показывала чужую розовую иконку (play-кнопка).** Причина: у процесса `pythonw.exe` не было явного AppUserModelID, и Windows группировала окно cdrDSave под сторонним закреплённым ярлыком (в панели задач была видна розовая иконка, хотя в заголовке и ресурсе exe уже была новая синяя иконка CDR).
- **Исправление:** перед созданием `tk.Tk()` вызывается `SetCurrentProcessExplicitAppUserModelID("Sunpole.cdrDSave")` в `gui/cdrdsave_gui.pyw`; для окна обновлений — `"Sunpole.cdrDSave.Updater"` в `src/cdrdsave_update.py`.
- **Проверено:** в панели задач GUI и окно обновлений теперь показываются отдельными кнопками с синей иконкой cdrDSave (страница CDR + бейдж сохранения); активная подложка/индикатор — под ними, розовая иконка больше не используется.
- **Планы:** добавлен `docs/ROADMAP.md` — отложенный план (не декабрь 2026): открытый доступ для всех (публичные GitHub/npm), поддержка любой установленной версии CorelDRAW, единый централизованный установщик «сначала зависимости, потом клиент», winget/автономный клиент; ссылка добавлена в README (EN/RU), `AGENTS.md`, `CONTINUE_HERE.md`.
- Версия **0.2.2** в `VERSION.txt`, `package.json`, README, бейджах и шаблоне issue; npm-пакет `cdrdsave@0.2.2` опубликован 23.12.2026 (см. раздел «Публикация» ниже).

### Проверки

- `python -m unittest discover -s tests -v` — **10/10 PASS**; `python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` — OK; `node --check bin\cdrdsave.mjs` — OK.
- Панель задач (снимок `Shell_TrayWnd`): процесс `pythonw.exe gui\cdrdsave_gui.pyw` → отдельная синяя иконка CDR, активный индикатор под ней; `cdrDSave.exe --update` → отдельная синяя иконка окна обновлений. `cdrDSave.exe` не менялся (53 760 Б, SHA-256 `6015FC82…A48691`).
- `npm pack --dry-run` — 27 файлов; `npm install -g github:sunpole/cdrDSave` обновлён до 0.2.2 после push; npm-канал после публикации — `up_to_date` 0.2.2; git-клон — `up_to_date` 0.2.2.
- GitHub Actions не используются; секреты не затрагивались. Ограничения 0.2.0/0.2.1 остаются в силе; независимая приёмка, Windows 10, масштаб 125–150% и контролируемый отказ CorelDRAW — UNKNOWN.

### Документация и совместная работа (23.12.2026)

- Добавлены **`docs/INSTALL.md`** (установка с нуля: зависимости, проверки, способы A/B/C, обновления, ошибки, удаление, приватность), **`docs/ARCHITECTURE.md`** (карта файлов, поток конвертации, GUI/AUMID, updater, лаунчер, npm-обёртка, тесты, расширение), **`PUBLISHING.md`** (чек-лист релиза и публикации в npm, текущее состояние), **`docs/MEDIA.md`** (скриншоты/social preview, как сняты и как обновлять).
- `README.md` (EN/RU): ссылки на новые документы, подробная установка, раздел «Участие и совместная работа», метки `good first issue`/`help wanted`, таблица «Другие проекты sunpole»; локальные ссылки README 13/13 существуют.
- `CONTRIBUTING.md` расширен под совместную работу: quick start контрибьютора, ссылки на архитектуру/установку/публикацию, идеи задач, порядок issue → branch → checks → PR, AI-раскрытие, запрет секретов/приватных CDR.
- GitHub: homepage `https://www.npmjs.com/package/cdrdsave`, добавлены topics; метки `good first issue`, `help wanted`, `documentation` доступны. Новые docs/PUBLISHING пока не входят в опубликованный npm tarball 0.2.2 (27 файлов); при следующем релизе добавить их в `package.json → files` (отмечено в PUBLISHING.md).

## 0.2.1 — 2026-12-23

### Исправлено

- **Иконка приложения заменена на уникальную.** В `assets/app.ico` (9 размеров), `assets/app-40.png`, `assets/app-64.png` была универсальная синяя иконка «стрелка вниз» из первой версии `cdr-downgrade`; она совпадает/похожа на иконку старой программы для библиотеки видео. Новая иконка cdrDSave: синий скруглённый квадрат, белая страница CDR с загнутым углом и надписью `CDR`, синий бейдж сохранения со стрелкой вниз. Обновлены `cdrDSave.exe` (пересобран с новой иконкой: 53 760 Б, SHA-256 `6015FC827E81D6384FE7F075217518375DBE88B66C2ABCA329E7A82417A48691`), ярлык `%USERPROFILE%\Tools\cdrDSave.lnk` → `cdrDSave.exe`, заголовок/панель задач GUI, окно обновлений, скриншоты и social preview.
- Версия **0.2.1** в `VERSION.txt`, `package.json`, README, бейджах и шаблоне issue; npm-пакет `cdrdsave@0.2.1` подготовлен, публикация по-прежнему ждёт подтверждения OTP владельцем (EOTP).
- Новые скриншоты: сохранение v27.3 → v19 за 10,5 с, новая иконка в заголовке и шапке; ready-скриншот и social preview пересняты.

### Проверки

- `python -m unittest discover -s tests -v` — **10/10 PASS**; `python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` — OK; `node --check bin\cdrdsave.mjs` — OK.
- `scripts/build-launcher.ps1` — PASS (53 760 Б, SHA-256 `6015FC827E81D6384FE7F075217518375DBE88B66C2ABCA329E7A82417A48691`); `cdrDSave.exe` запускает GUI с новой иконкой; новый ICO читается (16–256 px), Tk `iconbitmap` и ресурс exe используют новую иконку.
- Обновления: git-клон `up_to_date` 0.2.1 после push; npm-канал до публикации — E404; `npm pack --dry-run` — 27 файлов; установка `npm install -g github:sunpole/cdrDSave` обновлена до 0.2.1.
- GitHub Actions не используются; секреты не затрагивались. Ограничения 0.2.0 остаются в силе; независимая приёмка, Windows 10, масштаб 125–150%, контролируемый отказ CorelDRAW и публикация npm (EOTP) — UNKNOWN.

## 0.2.0 — 2026-12-23

### Структура и запускатор

- **Скрипты убраны из корня проекта:** движок/CLI — `src/cdrdsave.py`, обновления — `src/cdrdsave_update.py`, GUI — `gui/cdrdsave_gui.pyw`, npm-обёртка — `bin/cdrdsave.mjs`, сборка/установка — `scripts/`, тесты — `tests/`. В корне остались запускатор `cdrDSave.exe`, `package.json`, документация и папки.
- **Запускатор `cdrDSave.exe`:** C# WinExe (~36 КБ, .NET Framework 4.x), иконка; по умолчанию запускает GUI через `pythonw.exe` без окна консоли, `--update` открывает окно обновлений, `--version`/`--help` показывают сообщение. Исходник — `scripts/launcher/Program.cs`, сборка — `scripts/build-launcher.ps1` (встроенный `csc.exe`, без внешних пакетов).
- `scripts/install.ps1` теперь создаёт ярлык на `cdrDSave.exe` (запасной вариант — `pythonw.exe gui\cdrdsave_gui.pyw`), проверки Python 3.10+ и COM `CorelDRAW.Application.25` сохранены.

### Обновления из GitHub и npm

- **Новый модуль `src/cdrdsave_update.py`:** тёмное Tk-окно (`--gui`) и CLI (`--check`, `--apply`, `--json`).
  - Git-клон: `git fetch origin refs/heads/main:refs/remotes/origin/main`, сравнение `HEAD` с `origin/main`, при чистом рабочем дереве — только `git merge --ff-only origin/main`; при локальных изменениях или расхождении веток обновление отключается с пояснением (без `reset --hard` и force).
  - Глобальная установка npm (`node_modules\cdrdsave`): сравнение `VERSION.txt` с `npm view cdrdsave version`, установка — `npm install -g cdrdsave@latest`.
  - Локальная/переносимая копия: только ссылка на GitHub Releases, без автообновления.
- Сеть — только по явному действию (кнопка/команда); фоновых проверок и телеметрии нет; токены не читаются, не хранятся и не печатаются. git/npm используют собственную авторизацию.
- В GUI добавлена кнопка **«Обновления»** в нижней строке; запускатор поддерживает `cdrDSave.exe --update`.

### Терминал и npm

- Добавлен npm-пакет **`cdrdsave@0.2.0`** (`package.json`, `bin/cdrdsave.mjs`, Node.js >=18, `"os": ["win32"]`, без runtime-зависимостей; 27 файлов в tarball). Публикация в registry подготовлена, но `npm publish` вернул **EOTP** (нужно подтверждение в браузере владельцем); установка из GitHub работает сейчас — `npm install -g github:sunpole/cdrDSave` (проверено, установлено глобально).
- Команды: `cdrdsave` (GUI без консоли), `cdrdsave gui`, `cdrdsave convert <file.cdr> <version> [-o <out>] [--force]`, `cdrdsave <file.cdr> <version>`, `cdrdsave update [--check] [--json] [--gui]`, `cdrdsave --version`, `cdrdsave --help`.
- Python CLI остаётся доступен напрямую: `python src\cdrdsave.py ...`; GUI — `pythonw gui\cdrdsave_gui.pyw`.

### Тесты, документация, скриншоты

- `tests/test_cdrdsave.py`: **10 тестов** (было 8; добавлены проверки сравнения версий, определения канала git/npm/manual и поведения ручной копии).
- README (EN/RU) обновлён: установка через exe, npm и Python, раздел обновлений, новая структура проекта, версия 0.2.0, бейдж npm и тестов 10/10; скриншоты и social preview пересняты с кнопкой «Обновления» и актуальным временем 15,3 с.
- `SECURITY.md`, `CONTRIBUTING.md`, `CREDITS.md`, `docs/VERIFICATION.md`, `AGENTS.md`, `CONTINUE_HERE.md`, `docs/ROADMAP.md` (отложенные планы) обновлены/добавлены под новую структуру, сеть обновлений и неподписанный запускатор.

### Проверки

- `python -m unittest discover -s tests -v` — **10/10 PASS**; `python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` — OK; `node --check bin\cdrdsave.mjs` — OK.
- CLI через npm-шим: `cdrdsave convert SUMMIT_240х330х100.cdr 24 -o <temp>` — PASS (24 740 Б, 1 страница, 27 объектов, повторно открыт в CorelDRAW 25); Python CLI v16 — PASS (22 876 Б).
- GUI-сценарий: 8 групп PASS (v19, 0→100%, 10 последних файлов, журнал); визуально проверены новые скриншоты и кнопка «Обновления».
- Запускатор: `cdrDSave.exe` → GUI через `pythonw.exe` без консоли — PASS; `cdrDSave.exe --update` → окно обновлений — PASS.
- Обновления: git-клон — `--check`/`--apply` на актуальном `main` → `up_to_date` (0.2.0); git-логика «available → fast-forward» проверена на временном локальном remote: клон 0.2.0 (detached) → `--check` вернул `update_available` (код 10), `--apply` выполнил fast-forward до 0.2.1 (код 0).
- npm: `npm pack --dry-run` — 27 файлов; установка tarball в чистый префикс, `cdrdsave --version`/`--help`/`convert` — PASS; `npm install -g github:sunpole/cdrDSave` — PASS (временно в чистый префикс и глобально в `%USERPROFILE%\AppData\Roaming\npm`, `cdrdsave --version` → 0.2.0); публикация в registry — **EOTP, ожидает подтверждения владельца**; `cdrdsave update --check` до публикации корректно сообщает E404.
- GitHub Actions не используются; секреты не затрагивались.

### Ограничения

- Подмена версии неофициальна: сложные макеты v27+ могут не открыться или потерять оформление; гарантированно — только CorelDRAW не ниже исходной версии.
- Запускатор не подписан (возможно предупреждение SmartScreen при скачивании из сети) и требует установленного Python 3.10+ (это не встроенный Python).
- Применение обновления на реальном изменённом GitHub-репозитории, публикация npm (EOTP), независимая приёмка, Windows 10, масштаб 125–150% и контролируемый отказ CorelDRAW — UNKNOWN.

## 0.1.0 — 2026-12-23

### Возможности

- **Локальное пересохранение CDR 27+ в старые версии** (24 / 19 / 16 и другие, 25–11) через установленный CorelDRAW 2024 (v25.2) по COM: во временной копии подменяются маркеры версии (`content/root.dat`: `CDRU` → `CDRR`, 2700 → 2500, 27 → 25; `META-INF/metadata.xml`: `CoreVersion` → 2500), затем штатное `Save As` в CorelDRAW и повторное открытие для проверки. Оригинал не изменяется.
- **Тёмная Tkinter-оболочка без окна консоли:** карточки «Исходный файл» и «Куда сохранить», плитки версий 24 / 19 / 16 с нецветовой отметкой `✓`, меню «Другая версия ▾» (25–11), один главный акцент, кнопка «Показать в папке».
- **Детерминированный прогресс 0–100% по реальным этапам** (проверка файла → подготовка копии → открытие → сохранение → проверка), процент и фактическое время; ошибка отмечается на текущем этапе; «бесконечного» индикатора нет.
- **История последних 10 открытых файлов** в боковой панели: нажатие открывает файл, отсутствующие помечаются, пустое состояние, очистка истории с подтверждением; хранятся только пути в `%APPDATA%\cdrdsave\settings.json`.
- **Журнал** в отдельном окне: технические шаги без содержимого макета.
- **CLI** `python cdrdsave.py <файл> <версия> [-o <выход>] [--force]` с тем же движком и прогрессом в консоли.

### Оформление проекта

- Проект зарегистрирован как **063_cdrDSave** (`C:\Tools\063_cdrDSave`), приватный GitHub `sunpole/cdrDSave`, ветка `main`.
- Оформление в едином стиле проектов 057–060: двуязычный README с бейджами и скриншотами, `LICENSE` (MIT), `CREDITS.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `CHANGELOG.md`, `VERSION.txt`, `.gitattributes`, шаблоны `.github/` (issue forms и PR), `docs/VERIFICATION.md`, социальный превью `docs/assets/cdrdsave-social.png`.
- Добавлены локальный установщик ярлыка `scripts/install.ps1` (проверяет Python 3.10+, `pythonw.exe` и COM `CorelDRAW.Application.25`, создаёт `%USERPROFILE%\Tools\cdrDSave.lnk`, не копирует файлы и не требует прав администратора) и модульные тесты `tests/test_cdrdsave.py` на синтетических RIFF/ZIP-данных (без CorelDRAW).
- Исходная папка `%USERPROFILE%\Tools\cdr-downgrade` и старый ярлык `CDR Downgrade.lnk` оставлены резервом и не удалялись.

### Проверки

- `python -m unittest discover -s tests -v` — **8/8 PASS** (синтетический RIFF/ZIP, патч маркеров, неизменность источника, валидация `convert_file`).
- `python -m py_compile cdrdsave.py cdrdsave_gui.pyw` — OK.
- CLI из проекта: `SUMMIT_240х330х100.cdr` v27.3 → **v24** и → **v16** — PASS (прогресс 1→100 монотонен, 1 страница, 27 объектов, результат повторно открыт в CorelDRAW 25).
- GUI: сценарный тест 8 групп — PASS (включая пересохранение в v19 с прогрессом 0→100% и холодным стартом ~10,8 с, историю 10 файлов, журнал).
- Запуск ярлыка `cdrDSave.lnk` через `pythonw.exe` — PASS (без окна консоли).
- Визуальные скриншоты (`docs/assets/cdrdsave-overview-dark.png`, `cdrdsave-ready-dark.png`) и социальный превью проверены; демонстрационные пути — внутри `demo/` проекта (локально, не коммитятся).
- GitHub Actions не используются; секреты не затрагивались. Подробности — в [docs/VERIFICATION.md](docs/VERIFICATION.md).

### Ограничения

- Подмена версии неофициальна: сложные макеты v27+ с новыми эффектами/объектами могут не открыться или потерять оформление. Гарантированное сохранение без потерь — только CorelDRAW не ниже исходной версии.
- Независимая приёмка, масштаб 125–150% и контролируемый отказ CorelDRAW — UNKNOWN.
- Поддерживается установленный CorelDRAW 25; для другой версии приложения нужно менять константы `VIA_*` и проверять заново.
