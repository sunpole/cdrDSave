# Проверка cdrDSave 0.2.2 — 23.12.2026

Запись о фактических проверках проекта `063_cdrDSave`. Только подтверждённые результаты и явно обозначенные ограничения.
GitHub Actions не используются; секреты не затрагивались.

## Среда

- Windows 11 Pro, экран 1920×1080, масштаб 100% (96 dpi).
- Python 3.14.10 (Tk 9.0.4), PowerShell 7.7.1 (`pwsh`; установщик проверяет и Windows PowerShell 5.1+).
- Node.js 26.14.0, npm 11.21.3 (учётная запись npm — `sunpole`), git, `gh` (sunpole), .NET Framework 4.x `csc.exe`.
- CorelDRAW 2024 (v25.2.1.313), COM `CorelDRAW.Application.25`, локальная лицензия.
- Проект: `C:\Tools\063_cdrDSave`, приватный GitHub `sunpole/cdrDSave`, ветка `main`.
- ИИ-ассистент: OpenCode / DeepSeek V4.1 Flash 1214 (усилие не зафиксировано); uDesign 0.3.0 (`b3f615c`).

## Изменение 0.2.1–0.2.2 — иконка и панель задач

- Причина: в `assets/app.ico` (и `app-40.png`/`app-64.png`) с версии 0.1.0 лежала универсальная синяя иконка «стрелка вниз» (SHA-256 `FF1D8319…`); она похожа/совпадает на иконку старой программы для библиотеки видео, не является айдентикой cdrDSave и была заменена.
- Новая иконка: синий скруглённый квадрат, белая страница CDR с загнутым углом и надписью `CDR`, синий круглый бейдж сохранения со стрелкой вниз; исходная отрисовка 256×256.
- Файлы: `assets/app.ico` (44 556 Б, 9 размеров 16–256, SHA-256 `0CD6EA32…85D1C`), `assets/app-40.png` (3 327 Б), `assets/app-64.png` (6 210 Б). Проверено: ICO открывается Pillow, содержит размеры 16/20/24/32/40/48/64/128/256.
- Пересобран `cdrDSave.exe`: **53 760 Б**, SHA-256 `6015FC827E81D6384FE7F075217518375DBE88B66C2ABCA329E7A82417A48691`; ярлык `%USERPROFILE%\Tools\cdrDSave.lnk` ведёт на него.
- Пересняты скриншоты `docs/assets/cdrdsave-overview-dark.png` (10,5 с, новая иконка в заголовке и шапке), `cdrdsave-ready-dark.png`, `cdrdsave-social.png` (новая иконка). Визуально проверены.

- **0.2.2 — почему панель задач оставалась розовой:** у процесса `pythonw.exe` не было явного AppUserModelID, и Windows группировала окно cdrDSave под сторонним закреплённым ярлыком (розовая play-иконка), хотя заголовок/класс окна и ресурс exe уже использовали синюю иконку CDR. Исправлено: `SetCurrentProcessExplicitAppUserModelID("Sunpole.cdrDSave")` перед `tk.Tk()` в GUI и `"Sunpole.cdrDSave.Updater"` для окна обновлений. Проверено снимком `Shell_TrayWnd`: GUI и окно обновлений показываются отдельными кнопками с синей иконкой CDR, активная подложка/индикатор под ними; розовая иконка больше не используется.

## Автоматические проверки

| Что | Команда | Результат |
|---|---|---|
| Модульные тесты (без CorelDRAW/сети) | `python -m unittest discover -s tests -v` | **10/10 PASS** (0,055 с): 8 тестов ядра (синтетический RIFF `patch_root_dat`, маркеры 2500/25/2500, сохранение байта `0x01` и хвоста; отказ на не-RIFF/неполных чанках; `make_spoofed_copy` без изменения источника; не-ZIP passthrough; `detect_source_version`; валидация `convert_file`) + 2 теста помощников updater (сравнение версий; определение канала git/npm/manual и ручная копия `unavailable`) |
| Синтаксис Python | `python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` | **PASS** |
| Синтаксис npm-обёртки | `node --check bin\cdrdsave.mjs` | **PASS** |
| npm-пакет | `npm pack --dry-run --json` | **PASS**: `cdrdsave@0.2.2`, 27 файлов, финальный tarball 590 267 Б packed / 772 078 Б unpacked; `__pycache__`/`demo/`/тесты в tarball не входят |
| Установка npm из tarball | `npm install -g --prefix <temp-prefix> cdrdsave-0.2.0.tgz` (0.2.0) | **PASS**: установлен в чистый префикс, созданы шимы `cdrdsave.cmd`/`.ps1`/`cdrdsave`; для 0.2.2 tarball пересобран с новой иконкой |
| npm-терминал | `cdrdsave.cmd --version`, `--help`, `update --check` (до публикации), `convert ... 24 -o <temp>` | **PASS**: версия `cdrDSave 0.2.0` (проверка 0.2.0); справка; до публикации `update --check` корректно сообщает E404; `convert` через npm-шим — PASS (24 740 Б, 1 страница, 27 объектов, повторно открыт в CorelDRAW 25) |
| npm-установка с GitHub | `npm install -g github:sunpole/cdrDSave` | **PASS**: установлено глобально в `%USERPROFILE%\AppData\Roaming\npm`, `cdrdsave.cmd` найден в PATH; после push 0.2.2 переустановлено (см. ниже), `cdrdsave --version` → `cdrDSave 0.2.2` |
| Документация для контрибьюторов | README local refs, наличие docs/INSTALL.md, docs/ARCHITECTURE.md, docs/MEDIA.md, PUBLISHING.md, YAML `.github/`, запрет `C:\Users\...` в README | **PASS** (23.12.2026): README local links **13/13**, все новые документы на месте, YAML OK, пользовательских путей в README нет; npm `cdrdsave@0.2.2` содержит 27 файлов (новые docs не входят в опубликованный tarball; включить в следующий релиз) |
| Ссылки/YAML README | локальные ссылки/картинки README, YAML `.github/`, отсутствие `C:\Users\...` в README | **PASS** |
| Метаданные репозитория | `gh repo view sunpole/cdrDSave` | **PASS**: PUBLIC (23.12.2026), `main` = `origin/main`, дерево чистое; GitHub Actions отсутствуют |

## Запускатор `cdrDSave.exe`

| Что | Результат |
|---|---|
| Сборка | **PASS**: `./scripts/build-launcher.ps1` → `cdrDSave.exe`, 53 760 Б, SHA-256 `6015FC827E81D6384FE7F075217518375DBE88B66C2ABCA329E7A82417A48691`, C# 5 / .NET Framework 4.x, без NuGet/SDK |
| Запуск по умолчанию | **PASS**: `cdrDSave.exe` → процесс `pythonw.exe` с `gui\cdrdsave_gui.pyw`, окно `cdrDSave — понижение версии CorelDRAW`, консоль отсутствует, новая иконка в заголовке/шапке (скриншот проверен) |
| `--update` | **PASS**: `cdrDSave.exe --update` → `pythonw.exe src\cdrdsave_update.py --gui`, окно «Обновления — cdrDSave», тёмная тема, `up_to_date`, кнопка установки отключена; новая иконка в заголовке |
| `--version`, `--help` | **PASS** (окна сообщений с заголовками `cdrDSave` / `cdrDSave launcher`; `--version` показывает `cdrDSave 0.2.2`) |
| `scripts/install.ps1` | **PASS**: проверяет Python 3.10+, `pythonw.exe`, COM `CorelDRAW.Application.25`; ярлык `%USERPROFILE%\Tools\cdrDSave.lnk` пересоздан и ведёт на `cdrDSave.exe` |

## Обновления (`src/cdrdsave_update.py`)

| Сценарий | Результат |
|---|---|
| Git-клон, актуальное состояние | **PASS**: `--check`/`--apply` на `main` → `up_to_date`, версия 0.2.2 (`--check --json` — валидный JSON) |
| Git-логика «доступно обновление → fast-forward» | **PASS** на локальном тестовом remote (0.2.0 → 0.2.2): `--check` → `update_available`, версия 0.2.0 → 0.2.2, код 10; `--apply` → `updated`, `git merge --ff-only origin/main`, HEAD `0ad2088`, код 0 |
| Git: грязное дерево / расхождение | Логика блокировки реализована (dirty → `can_apply=false`, diverged → `blocked`); отдельный сценарий apply при dirty не запускался — **WARN** |
| npm-канал | **PASS** (после публикации 0.2.2): `cdrdsave update --check` из registry-установки → канал npm, `up_to_date` 0.2.2, код 0; до публикации ожидаемо возвращал E404 |
| Ручная/переносимая копия | **PASS** (unit-тест): `unavailable`, `can_apply=false`, только ссылка GitHub Releases; сеть не вызывается |
| GUI обновлений | **PASS**: открывается из `cdrDSave.exe --update` и кнопки «Обновления»; авто-проверка при открытии, кнопка установки активна только при `update_available` и `can_apply`; подтверждение перед установкой; после применения — сообщение «Перезапустите cdrDSave» |
| Реальное применение будущего релиза на GitHub | не наблюдалось (текущий main = 0.2.2) — **UNKNOWN** |
| Сеть/секреты | сеть только при явном вызове; фоновых проверок и телеметрии нет; токены не читаются/не хранятся/не печатаются; git/npm используют собственную авторизацию |

## Проверки с CorelDRAW 25

| Сценарий | Вход / цель | Результат |
|---|---|---|
| CLI Python | `python src\cdrdsave.py "SUMMIT_240х330х100.cdr" 24 -o <temp>` | **PASS**: прогресс 1→100 монотонен, 1 страница, 27 объектов, результат повторно открыт в CorelDRAW 25 |
| CLI v16 | `python src\cdrdsave.py "SUMMIT_240х330х100.cdr" 16 -o <temp>` | **PASS**: 22 876 Б, 1 страница, 27 объектов, повторное открытие — OK |
| CLI через npm-шим | `cdrdsave.cmd convert "SUMMIT_240х330х100.cdr" 24 -o <temp>` | **PASS**: 24 740 Б, 1 страница, 27 объектов, повторное открытие — OK |
| GUI-сценарий | `SUMMIT_240х330х100.cdr` → v19 через оболочку | **PASS** (8 групп): начальное состояние, выбор v27 и авто-путь, плитки/другая версия, ручной путь, пересохранение с прогрессом 0→100% и фактическим временем, сброс после смены версии, история 10 файлов/дубликаты/отсутствующий файл, журнал |
| Визуальная проверка | `docs/assets/cdrdsave-overview-dark.png`, `cdrdsave-ready-dark.png`, `cdrdsave-social.png` | **PASS** (23.12.2026): новая иконка в заголовке/шапке, кнопка «Обновления», 10 последних файлов, зелёная полоса 100% и время 10,5 с (в 0.2.0 было 15,3 с — время зависит от запуска CorelDRAW); social preview с новой иконкой |

Демонстрационные файлы для скриншотов лежат в локальной папке `demo/` внутри проекта (в `.gitignore`, в репозиторий не входит).
В README-скриншотах и тексте нет `C:\Users\...`.

## Публикация и публичный доступ (23.12.2026)

- **Репозиторий PUBLIC:** `gh repo view sunpole/cdrDSave` → `isPrivate=false`, visibility `PUBLIC`; анонимный `https://api.github.com/repos/sunpole/cdrDSave` → HTTP 200; анонимный `git ls-remote https://github.com/sunpole/cdrDSave.git` → ветка `main` и тег `v0.2.2` доступны; включено private vulnerability reporting.
- **Аудит перед публикацией:** в 37 отслеживаемых файлах токенов/паролей/приватных ключей не найдено; личные пути (`C:\Users\akits`) и временные пути заменены в документации на `%USERPROFILE%`, `C:\Tools\063_cdrDSave`, `<temp>`. В истории коммитов остаётся email автора `akitsatnafiya@gmail.com` и старые пути (история не переписывалась).
- **npm publish `cdrdsave@0.2.2`:** выполнен через видимое окно PowerShell с TTY: `npm login --auth-type=web` (подтверждение в браузере владельцем), затем `npm publish --access public` → exit 0. Registry: `latest` = **0.2.2**, 27 файлов, 590,4 КБ packed / 772,7 КБ unpacked (`dist.unpackedSize` = 772 716), shasum `374b7badb833ee06d012268066375f6592e672c6`. При первой публикации registry создал служебный stub `0.0.0-stage` (placeholder, не рабочая версия; `latest` указывает на 0.2.2).
- **Проверка из registry:** `npm install -g cdrdsave@0.2.2` → PASS (глобально в `%USERPROFILE%\AppData\Roaming\npm`), `cdrdsave --version` → `cdrDSave 0.2.2`, `cdrdsave update --check` → канал npm, `up_to_date` 0.2.2, exit 0.
- **Ранее проверенное до публикации:** `npm install -g github:sunpole/cdrDSave` PASS; tarball в чистом префиксе, `cdrdsave convert` PASS. Попытка `npm publish` для 0.2.0 останавливалась на EOTP (505,7 КБ, shasum `1e8ed3d7836dc15580859b8ef5b9d48492bf11c1`) — преодолено interactive web-auth публикацией 0.2.2.

## Что осталось непроверенным

- **UNKNOWN:** применение обновления из реального нового релиза GitHub/npm (git-логика проверена на локальном remote, npm-канал проверен на up_to_date); независимая приёмка другим агентом/человеком; Windows 10; масштаб 125–150%; контролируемый отказ CorelDRAW; сложные документы v27+ с эффектами, таблицами, несколькими страницами, шрифтами и внедрёнными объектами (проверен простой макет: 1 страница, 27 объектов).
- **WARN:** ветка `scripts/install.ps1 -Uninstall` не запускалась, чтобы не удалять файлы (протокол); `cdrDSave.exe` не подписан (SmartScreen может предупредить); подмена версии неофициальна и не гарантирует сохранность нового оформления.
- **N/A:** GitHub Actions, телеметрия, секреты в проекте не используются.

## Как повторить

```powershell
cd C:\Tools\063_cdrDSave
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
