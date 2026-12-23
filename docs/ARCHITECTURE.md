# Архитектура cdrDSave (для разработчиков и контрибьюторов)

Документ описывает, как устроен проект 0.2.2 и где что менять. Пользовательская инструкция — в [INSTALL.md](INSTALL.md) и [README.md](../README.md); план развития — в [ROADMAP.md](ROADMAP.md); правила участия — в [CONTRIBUTING.md](../CONTRIBUTING.md).

## Коротко

cdrDSave — локальная Windows-утилита без runtime-зависимостей: Python 3.10+ (стандартная библиотека + Tkinter), PowerShell для COM-автоматизации CorelDRAW, C# WinExe-лаунчер и Node.js-обёртка (только встроенные модули) для npm. Внешние Python/npm-пакеты не используются; сеть — только в модуле обновлений по явному действию.

```
Пользователь
  ├─ cdrDSave.exe (C# WinExe, root) ──► pythonw.exe gui\cdrdsave_gui.pyw
  │       └─ --update ───────────────► pythonw.exe src\cdrdsave_update.py --gui
  ├─ cdrdsave (npm bin → bin\cdrdsave.mjs) ──► gui / src\cdrdsave.py / updater
  └─ python src\cdrdsave.py ... (CLI)
```

## Карта файлов

| Путь | Роль |
|---|---|
| `cdrDSave.exe` | Собранный C# WinExe-лаунчер (иконка, GUI без консоли, `--update`, `--version`, `--help`). Не является встроенным Python runtime |
| `scripts/launcher/Program.cs` | Исходник лаунчера (C# 5, WinForms только для MessageBox). Ищет `pythonw.exe`: `CDRDSAVE_PYTHONW` → локальные `.venv`/`venv` → PATH → `pyw.exe -3` → реестр PythonCore |
| `scripts/build-launcher.ps1` | Сборка `cdrDSave.exe` встроенным .NET Framework 4.x `csc.exe` с `/win32icon:assets\app.ico` |
| `scripts/install.ps1` | Проверяет Python/COM, создаёт ярлык на `cdrDSave.exe` (или на `pythonw.exe gui\cdrdsave_gui.pyw`, если exe ещё не собран); `-Uninstall` удаляет только ярлык |
| `src/cdrdsave.py` | Движок и CLI: чтение CDR (ZIP), подмена маркеров версии во временной копии, запуск PowerShell COM CorelDRAW 25, `Save As`, повторное открытие-проверка, прогресс, валидация; `patch_root_dat`, `make_spoofed_copy`, `detect_source_version`, `read_core_version`, `convert_file` |
| `src/cdrdsave_update.py` | Обновления: CLI (`--check`, `--apply`, `--json`, `--gui`) и тёмное Tk-окно; каналы git / npm / manual; форматтеры, сравнение версий, проверки состояния |
| `gui/cdrdsave_gui.pyw` | Тёмная Tkinter-оболочка: тема/токены, карточки файла и сохранения, плитки 24/19/16 + меню 25–11, детерминированный прогресс, история 10 файлов, журнал, запуск окна обновлений; AppUserModelID |
| `bin/cdrdsave.mjs` | npm CLI-обёртка на Node ESM (без зависимостей): поиск Python, запуск GUI/движка/обновления, команды `gui`, `convert`, `update`, `--version`, `--help`, прямой вызов `<file.cdr> <version>` |
| `assets/` | `app.ico` (9 размеров 16–256), `app-40.png`, `app-64.png`, иконки интерфейса (`folder-*`, `history-56.png`) |
| `tests/test_cdrdsave.py` | 10 unit-тестов (unittest): 8 на синтетических RIFF/ZIP-данных без CorelDRAW + 2 на помощники updater; сеть/CorelDRAW/GUI не требуются |
| `package.json` | npm-пакет `cdrdsave@0.2.2`: `bin`, белый список `files`, `os: ["win32"]`, `engines.node >=18`, скрипты `test`/`prepublishOnly` |
| `docs/` | `INSTALL.md`, `ARCHITECTURE.md`, `VERIFICATION.md`, `ROADMAP.md`, `MEDIA.md`, `assets/` (скриншоты и social preview) |
| `PUBLISHING.md` | Чек-лист релиза и публикации в npm/GitHub |
| `README.md`, `CHANGELOG.md`, `VERSION.txt`, `LICENSE`, `CREDITS.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `AGENTS.md`, `CONTINUE_HERE.md` | Пользовательская и проектная документация, правила |

## Как работает конвертация

1. **Вход:** исходный CDR (ZIP-контейнер CorelDRAW) и целевая версия 1–25. CLI/GUI проверяют существование файла, диапазон версии и запрет записи поверх исходника; существующий выходной файл требует `--force`/подтверждения.
2. **Подготовка копии (`make_spoofed_copy`):** ZIP распаковывается во временную папку. Если файл похож на CDR 27+ (ZIP с `content/root.dat`/`META-INF/metadata.xml`), в копии меняются только маркеры версии:
   - `content/root.dat` (RIFF): форма `CDRU` → `CDRR`, `fver`: CoreVersion 2700 → 2500 (u16 на offset +8 от данных), major 27 → 25 (+14), `vrsn`: CoreVersion 2700 → 2500 (+8); байт `0x01` и прочие данные не трогаются; размер RIFF не меняется;
   - `META-INF/metadata.xml`: `CoreVersion` 2700 → 2500; `AppVersion` и остальные теги сохраняются;
   - не-CDR/не-ZIP файлы возвращаются как есть (без подмены), `spoofed=false`.
   Оригинал не открывается на запись; временная копия удаляется по завершении.
3. **COM-автоматизация (`POWERSHELL_SCRIPT`):** PowerShell (`CorelDRAW.Application.25`) открывает исправленную копию, вызывает штатный `Save As` в целевую версию (по пути вывода), закрывает документ и заново открывает результат для проверки (`ReadOnly`), возвращая страницы/объекты. Модальные окна CorelDRAW приводят к таймауту и понятной ошибке, а не к вечному ожиданию.
4. **Прогресс:** PowerShell печатает маркеры `@@PROGRESS <pct> <text>` по факту завершения этапов; Python читает stdout построчно и вызывает `progress(pct, text)`. Движок гарантирует монотонные события (1→3→4…18→20→24→40→44→80→96→100). GUI рисует процент/полосу/время только по этим событиям; «бесконечных» анимаций нет. Время измеряется от старта конвертации.
5. **Проверка и журнал:** успех = документ открыт после сохранения; в журнал пишутся технические шаги и пути, без текста/содержимого макета.

### Важные ограничения движка

- Поддерживается только установленный CorelDRAW 2024 (v25), константы `VIA_*` в `src/cdrdsave.py` зашиты под 25.2.1.313. Универсальная поддержка версий — в [ROADMAP.md](ROADMAP.md), не начинать без решения владельца.
- Подмена маркеров неофициальна; CorelDRAW 25 читает только то, что понимает. Сложные документы v27+ могут не открыться/потерять эффекты. Подмену версии нельзя считать гарантией совместимости.
- Документ с версией не новее 25 не требует подмены, но движок всё равно работает через установленный CorelDRAW 25.

## GUI (`gui/cdrdsave_gui.pyw`)

- Тёмная тема: токены `C` (`bg`, `surface`, `border`, `text`, `muted`, `accent` и т.д.), шрифты Segoe UI Variable с откатом на Segoe UI; один главный синий акцент; нецветовая отметка выбранной версии `✓`.
- Состояние: `source_path`, `output_path` (ручной или автоматический), выбранная версия, последние 10 файлов, журнал, прогресс/статус/время, занятость.
- Настройки: `%APPDATA%\cdrdsave\settings.json` (`recent`, `last_version`, `last_dir`); для изоляции — env `CDRDSAVE_SETTINGS` / `CDR_DOWNGRADE_SETTINGS`. Хранятся только пути и версия, без содержимого CDR.
- **AppUserModelID:** в `main()` до `tk.Tk()` вызывается `SetCurrentProcessExplicitAppUserModelID("Sunpole.cdrDSave")`. Без этого Windows группирует окно `pythonw.exe` под чужим закреплённым ярлыком и показывает чужую иконку в панели задач. Не удалять; для окна обновлений используется `Sunpole.cdrDSave.Updater`.
- Кнопка «Обновления» запускает `python src\cdrdsave_update.py --gui` отдельным процессом `pythonw.exe`.
- Клавиатура/доступность: Return/Space активируют плитки и строки истории, фокус на кнопках, контраст обычного текста ≥ 4.5:1; при изменении темы проверять контраст.

## Обновления (`src/cdrdsave_update.py`)

- Определение канала (`detect_channel`): `.git` в корне → `git`; путь содержит `node_modules` → `npm`; иначе `manual`.
- **git:** `git fetch origin refs/heads/main:refs/remotes/origin/main`; сравнение `HEAD` с `origin/main`; `--check` возвращает `up_to_date` / `update_available` (код 10) / `blocked`; `--apply` вызывает только `git merge --ff-only origin/main` и только при чистом дереве (`git status --porcelain` пуст). Никаких `reset --hard`, force, stash или удаления файлов.
- **npm:** `npm view cdrdsave version --json`; сравнение с `VERSION.txt` через `compare_versions`; при новой версии `--apply` запускает `npm install -g cdrdsave@latest`. На Windows `.cmd` запускается через `cmd.exe /d /c`.
- **manual:** ничего не скачивает, возвращает ссылку на GitHub Releases и `can_apply=false`.
- **GUI updater:** отдельное тёмное окно с автопроверкой при открытии; кнопка установки активна только для `update_available && can_apply`; перед установкой подтверждение; после `updated` — сообщение перезапустить программу. Сеть — только при открытии окна/нажатии кнопки или явной CLI-команде; токены не читаются/не печатаются, авторизация git/npm — их собственная.
- `--check` коды выхода: `0` up_to_date, `10` update_available, `1` error/unavailable; `--apply` — `0` успех/не требуется, `1` ошибка.

## Лаунчер и npm

- **`cdrDSave.exe`**: ищет `pythonw.exe` (`CDRDSAVE_PYTHONW` → `.venv\Scripts\pythonw.exe`, `venv\Scripts\pythonw.exe`, `pythonw.exe` рядом → PATH → `pyw.exe -3` → реестр PythonCore), затем запускает `gui\cdrdsave_gui.pyw` (или `src\cdrdsave_update.py --gui` при `--update`) с `UseShellExecute=false`, `CreateNoWindow=true`. Не содержит Python и не обновляет сам себя; при изменении `Program.cs` пересобрать `scripts\build-launcher.ps1` и закоммитить новый exe. Не подписан — SmartScreen может предупреждать.
- **`bin/cdrdsave.mjs`**: Node ESM без зависимостей. Для GUI ищет `pythonw.exe` (env `CDRDSAVE_PYTHONW`, PATH, `pyw.exe -3`), для CLI — `python.exe`/`py.exe -3`; `gui` стартует detached без консоли; `convert`/`update` пробрасывают аргументы в Python; `update` без `--check` добавляет `--apply`; `--version` читает `VERSION.txt`. Пакет `"os": ["win32"]`; файлы для npm перечислены в `package.json → files` (27 файлов, без `demo/`, `__pycache__`, тестов).

## Тесты и проверки

```powershell
python -m unittest discover -s tests -v                 # 10/10, без CorelDRAW/сети
python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw
node --check bin\cdrdsave.mjs
.\scripts\build-launcher.ps1
npm pack --dry-run
```

- `tests/test_cdrdsave.py`:
  - `PatchRootDatTests`: подмена маркеров синтетического RIFF, сохранение байта `0x01`/хвоста, отказ на не-RIFF и неполных чанках.
  - `SpoofedCopyTests`: `make_spoofed_copy` патчит ZIP-копию, не меняет исходник, сохраняет `AppVersion` и данные, прогресс 4–18 монотонен; не-ZIP passthrough; `detect_source_version`.
  - `ConvertValidationTests`: нет файла, версия вне 1–25, совпадение output с source, существующий output без `--force`.
  - `UpdaterHelperTests`: `compare_versions`, `detect_channel` (git/npm/manual), ручная копия `unavailable`.
- Полные проверки с CorelDRAW и отчёты — в [VERIFICATION.md](VERIFICATION.md); при изменении COM/версий/лаунчера/обновлений дополнять `docs/VERIFICATION.md` и `CHANGELOG.md`.
- GitHub Actions не используются (по решению владельца); проверки запускаются локально. Новые runtime-зависимости (pip/npm) не добавлять без согласия владельца.

## Как расширять

- **Новая функциональность GUI/движка:** сначала тест (хелпер без CorelDRAW, если возможно), затем код; сохранять детерминированный прогресс, тёмную тему, контраст, отсутствие сети в движке/GUI.
- **Изменения обновлений:** сеть только по явному действию; не читать/не печатать токены; git — только fast-forward; npm — фиксированное имя пакета; обновить тесты и `VERIFICATION.md`.
- **Изменения лаунчера:** `scripts/launcher/Program.cs` → `.\scripts\build-launcher.ps1` → закоммитить обновлённый `cdrDSave.exe`; проверить GUI, `--update`, `--version`, `--help`.
- **Поддержка любых версий CorelDRAW / единый установщик / автономный Python** — это отдельные крупные работы из [ROADMAP.md](ROADMAP.md); не начинать в декабре 2026 и без решения владельца. При старте: вынести `VIA_*` в таблицу версий, автоопределение `CorelDRAW.Application.*`, матрица тестов, затем упаковка runtime.
- **Релиз:** см. [PUBLISHING.md](../PUBLISHING.md).

## Правила для контрибьюторов

См. [CONTRIBUTING.md](../CONTRIBUTING.md) и [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md). Вопросы — GitHub Issues (шаблоны bug/feature); уязвимости — приватно по [SECURITY.md](../SECURITY.md). Не публикуйте чужие/конфиденциальные CDR, пути и токены.
