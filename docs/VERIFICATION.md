# Проверка cdrDSave 0.2.0 — 23.12.2026

Запись о фактических проверках проекта `063_cdrDSave`. Только подтверждённые результаты и явно обозначенные ограничения.
GitHub Actions не используются; секреты не затрагивались.

## Среда

- Windows 11 Pro, экран 1920×1080, масштаб 100% (96 dpi).
- Python 3.14.10 (Tk 9.0.4), PowerShell 7.7.1 (`pwsh`; установщик проверяет и Windows PowerShell 5.1+).
- Node.js 26.14.0, npm 11.21.3 (учётная запись npm — `sunpole`), git, `gh` (sunpole), .NET Framework 4.x `csc.exe`.
- CorelDRAW 2024 (v25.2.1.313), COM `CorelDRAW.Application.25`, локальная лицензия.
- Проект: `E:\!CODE_CLUB\2026\063_cdrDSave`, приватный GitHub `sunpole/cdrDSave`, ветка `main`.
- ИИ-ассистент: OpenCode / DeepSeek V4.1 Flash 1214 (усилие не зафиксировано); uDesign 0.3.0 (`b3f615c`).

## Автоматические проверки

| Что | Команда | Результат |
|---|---|---|
| Модульные тесты (без CorelDRAW/сети) | `python -m unittest discover -s tests -v` | **10/10 PASS** (0,045 с): 8 тестов ядра (синтетический RIFF `patch_root_dat`, маркеры 2500/25/2500, сохранение байта `0x01` и хвоста; отказ на не-RIFF/неполных чанках; `make_spoofed_copy` без изменения источника; не-ZIP passthrough; `detect_source_version`; валидация `convert_file`) + 2 теста помощников updater (сравнение версий; определение канала git/npm/manual и ручная копия `unavailable`) |
| Синтаксис Python | `python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` | **PASS** |
| Синтаксис npm-обёртки | `node --check bin\cdrdsave.mjs` | **PASS** |
| npm-пакет | `npm pack --dry-run --json` | **PASS**: `cdrdsave@0.2.0`, 27 файлов, финальный tarball 507 222 Б packed / 711 780 Б unpacked (попытка публикации — 505,7 КБ); `__pycache__`/`demo/`/тесты в tarball не входят |
| Установка npm из tarball | `npm install -g --prefix <temp-prefix> cdrdsave-0.2.0.tgz` | **PASS**: установлен в чистый префикс, созданы шимы `cdrdsave.cmd`/`.ps1`/`cdrdsave` |
| npm-терминал | `cdrdsave.cmd --version`, `--help`, `update --check` (до публикации), `convert ... 24 -o <temp>` | **PASS**: версия `cdrDSave 0.2.0`; справка; до публикации `update --check` корректно сообщает E404; `convert` через npm-шим — PASS (24 740 Б, 1 страница, 27 объектов, повторно открыт в CorelDRAW 25) |
| npm-установка с GitHub | `npm install -g github:sunpole/cdrDSave` (сначала в чистый префикс, затем глобально) | **PASS**: 1 пакет, `cdrdsave --version` → `cdrDSave 0.2.0`; глобально установлен в `C:\Users\akits\AppData\Roaming\npm`, `Get-Command cdrdsave.cmd` находит шим; `cdrdsave update --check` → npm-канал `E404` (пакет ещё не в registry) |
| Ссылки/YAML README | локальные ссылки/картинки README, YAML `.github/`, отсутствие `C:\Users\...` в README | **PASS** |
| Метаданные репозитория | `gh repo view sunpole/cdrDSave` | **PASS**: PRIVATE, `main` = `origin/main`, дерево чистое; GitHub Actions отсутствуют |

## Запускатор `cdrDSave.exe`

| Что | Результат |
|---|---|
| Сборка | **PASS**: `./scripts/build-launcher.ps1` → `E:\!CODE_CLUB\2026\063_cdrDSave\cdrDSave.exe`, 35 840 Б, SHA-256 `218EC14943A5D69E8CE84D0F1B4C83894067918DFDE988C9B5258F8FA6C4463E`, C# 5 / .NET Framework 4.x, без NuGet/SDK |
| Запуск по умолчанию | **PASS**: `cdrDSave.exe` → процесс `pythonw.exe` с `gui\cdrdsave_gui.pyw`, окно `cdrDSave — понижение версии CorelDRAW`, консоль отсутствует, GUI отвечает; скриншот проверен |
| `--update` | **PASS**: `cdrDSave.exe --update` → `pythonw.exe src\cdrdsave_update.py --gui`, окно «Обновления — cdrDSave», тёмная тема, статус `up_to_date`, кнопка «Установить обновление» отключена; скриншот проверен |
| `--version`, `--help` | **PASS** (окна сообщений с заголовками `cdrDSave` / `cdrDSave launcher` появляются; текст — из `VERSION.txt`/справки) |
| `scripts/install.ps1` | **PASS**: проверяет Python 3.10+, `pythonw.exe`, COM `CorelDRAW.Application.25`; создаёт ярлык с целью `E:\!CODE_CLUB\2026\063_cdrDSave\cdrDSave.exe` и рабочей папкой проекта (проверено на временном пути ярлыка) |

## Обновления (`src/cdrdsave_update.py`)

| Сценарий | Результат |
|---|---|
| Git-клон, актуальное состояние | **PASS**: `python src\cdrdsave_update.py --check` и `--apply` на `main` (`b5bf5874`) → `up_to_date`, «Установлена последняя версия из GitHub»; версия 0.2.0; `--check --json` — валидный JSON |
| Git-логика «доступно обновление → fast-forward» | **PASS** на временном локальном remote (`F:\...\updater_git_test_20261223_c`): в remote добавлен коммит `0ad2088e` с `VERSION.txt` 0.2.1; локальный клон переведён на `b5bf5874` (0.2.0, чисто); `--check` → `update_available`, версия 0.2.0 → 0.2.1, `b5bf5874 → 0ad2088e`, код 10; `--apply` → `updated`, `git merge --ff-only origin/main`, версия 0.2.1, HEAD `0ad2088`, код 0 |
| Git: грязное дерево / расхождение | Логика блокировки реализована (dirty → `can_apply=false`, diverged → `blocked`); отдельный сценарий apply при dirty не запускался — **WARN** |
| npm-канал | до публикации `update --check` из npm-установки → `error` с сообщением «Пакет cdrdsave ещё не опубликован в npm (E404)», код 1; после публикации — **UNKNOWN** (публикация заблокирована EOTP, см. ниже) |
| Ручная/переносимая копия | **PASS** (unit-тест): `unavailable`, `can_apply=false`, только ссылка GitHub Releases; сеть не вызывается |
| GUI обновлений | **PASS**: открывается из `cdrDSave.exe --update` и кнопки «Обновления»; авто-проверка при открытии, кнопка установки активна только при `update_available` и `can_apply`; предупреждение-подтверждение перед установкой; после применения — сообщение «Перезапустите cdrDSave» |
| Реальное применение будущего релиза на GitHub | не наблюдалось (текущий main = 0.2.0) — **UNKNOWN** |
| Сеть/секреты | сеть только при явном вызове; фоновых проверок и телеметрии нет; токены не читаются/не хранятся/не печатаются; git/npm используют собственную авторизацию |

## Проверки с CorelDRAW 25

| Сценарий | Вход / цель | Результат |
|---|---|---|
| CLI Python | `python src\cdrdsave.py "SUMMIT_240х330х100.cdr" 24 -o <temp>` | **PASS**: прогресс 1→100 монотонен, 1 страница, 27 объектов, результат повторно открыт в CorelDRAW 25 |
| CLI v16 | `python src\cdrdsave.py "SUMMIT_240х330х100.cdr" 16 -o <temp>` | **PASS**: 22 876 Б, 1 страница, 27 объектов, повторное открытие — OK |
| CLI через npm-шим | `cdrdsave.cmd convert "SUMMIT_240х330х100.cdr" 24 -o <temp>` | **PASS**: 24 740 Б, 1 страница, 27 объектов, повторное открытие — OK |
| GUI-сценарий | `SUMMIT_240х330х100.cdr` → v19 через оболочку | **PASS** (8 групп): начальное состояние, выбор v27 и авто-путь, плитки/другая версия, ручной путь, пересохранение с прогрессом 0→100% и фактическим временем, сброс после смены версии, история 10 файлов/дубликаты/отсутствующий файл, журнал |
| Визуальная проверка | `docs/assets/cdrdsave-overview-dark.png`, `cdrdsave-ready-dark.png`, `cdrdsave-social.png` | **PASS** (23.12.2026): новая кнопка «Обновления» в нижней строке, бренд `cdrDSave`, 10 последних файлов, зелёная полоса 100% и время 15,3 с (последний прогон; ранее холодный старт ~10,8 с); social preview обновлён («без телеметрии») |

Демонстрационные файлы для скриншотов лежат в локальной папке `demo/` внутри проекта (в `.gitignore`, в репозиторий не входит).
В README-скриншотах и тексте нет `C:\Users\...`.

## Публикация npm

- Пакет `cdrdsave@0.2.0` подготовлен; `npm whoami` = `sunpole`, имя `cdrdsave` в registry свободно (до публикации — 404).
- **Попытка `npm publish` (23.12.2026):** `prepublishOnly` (10/10 тестов) прошёл, tarball 27 файлов, 505,7 КБ packed / 706,6 КБ unpacked, shasum `1e8ed3d7836dc15580859b8ef5b9d48492bf11c1`; публикация остановлена ошибкой **EOTP** — требуется подтверждение одноразового пароля в браузере владельца. Ссылка/токен не перехватывались, секреты не читались; попытка не повторялась бесконечно.
- **Что работает до публикации:** `npm install -g github:sunpole/cdrDSave` (проверено в чистом префиксе и глобально в `C:\Users\akits\AppData\Roaming\npm`), `cdrdsave --version` → `cdrDSave 0.2.0`, `cdrdsave convert ...` — PASS; локальная установка tarball в чистый префикс — PASS.
- **Что ожидает владельца:** подтвердить OTP/вход в npm и выполнить `npm publish` в `E:\!CODE_CLUB\2026\063_cdrDSave` (или сообщить, когда можно повторить). После публикации проверить `npm view cdrdsave version` → 0.2.0, `npm install -g cdrdsave@0.2.0` и `cdrdsave update --check` (канал npm → `up_to_date`). Сейчас npm-канал у npm-установки возвращает E404 — это ожидаемо и не маскируется.

## Что осталось непроверенным

- **UNKNOWN:** независимая приёмка другим агентом/человеком; Windows 10; масштаб 125–150%; контролируемый отказ CorelDRAW; сложные документы v27+ с эффектами, таблицами, несколькими страницами, шрифтами и внедрёнными объектами (проверен простой макет: 1 страница, 27 объектов).
- **UNKNOWN:** публикация npm (EOTP — нужно подтверждение владельца) и пост-публикационная проверка npm-канала; применение обновления из реального нового релиза GitHub/npm (git-логика проверена на локальном remote); ветка `scripts/install.ps1 -Uninstall` не запускалась, чтобы не удалять файлы (по протоколу); `cdrDSave.exe` не подписан (SmartScreen может предупредить).
- **WARN:** подмена версии неофициальна и не гарантирует сохранность нового оформления; для гарантированного результата нужен CorelDRAW не ниже исходной версии.
- **N/A:** GitHub Actions, телеметрия, секреты в проекте не используются.

## Как повторить

```powershell
cd E:\!CODE_CLUB\2026\063_cdrDSave
python -m unittest discover -s tests -v
python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw
node --check bin\cdrdsave.mjs
.\scripts\build-launcher.ps1
python src\cdrdsave.py "C:\path\sample_v27.cdr" 24 -o "C:\path\out_v24.cdr"
pythonw gui\cdrdsave_gui.pyw
.\scripts\install.ps1 -ShortcutPath "$env:TEMP\cdrDSave-test.lnk"
python src\cdrdsave_update.py --check
npm pack --dry-run
```

Для GUI-проверки без CorelDRAW можно временно указать `CDRDSAVE_SETTINGS` (или `CDR_DOWNGRADE_SETTINGS`) на отдельный JSON-файл настроек,
чтобы не менять реальную историю в `%APPDATA%\cdrdsave\settings.json`. Для запускатора предусмотрены `CDRDSAVE_PYTHONW` и
`CDRDSAVE_PYTHON` (переопределяют путь к Python), для npm-обёртки — `CDRDSAVE_PYTHONW`/`CDRDSAVE_PYTHON`.
