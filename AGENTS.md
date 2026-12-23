# AGENTS.md — 063_cdrDSave

Правила для ИИ-агентов. Дополняют корневой `E:\!CODE_CLUB\AGENTS.md` и не противоречат ему.
Читать до любой правки.

## Вход

- `README.md` — как пользоваться (GUI, `cdrDSave.exe`, npm `cdrdsave`, обновления) и структура.
- `CONTINUE_HERE.md` — текущее состояние, проверки, что осталось.
- `docs/ROADMAP.md` — отложенные планы: публичный доступ, любые версии CorelDRAW, единый установщик «сначала зависимости, потом клиент». Не начинать без решения владельца (не декабрь 2026).
- `CHANGELOG.md`, `VERSION.txt`, `docs/VERIFICATION.md` — версия, история, доказательства проверок.
- `SECURITY.md`, `CONTRIBUTING.md`, `CREDITS.md`.

## Устройство

- **Корень:** `cdrDSave.exe` (C# WinExe-запускатор, исходник `scripts/launcher/Program.cs`), `package.json` (npm-пакет `cdrdsave`), документация, `.github/`.
  Скрипты в корне не держать.
- **Скрипты глубже:** движок/CLI — `src/cdrdsave.py`; обновления — `src/cdrdsave_update.py`; GUI — `gui/cdrdsave_gui.pyw`;
  npm-обёртка — `bin/cdrdsave.mjs`; сборка/установка — `scripts/build-launcher.ps1`, `scripts/install.ps1`;
  тесты — `tests/test_cdrdsave.py`.
- **Запускатор:** `cdrDSave.exe` запускает GUI через `pythonw.exe` без консоли, `--update` — окно обновлений, `--version`/`--help` — сообщения.
  Пересборка после правок `Program.cs`: `./scripts/build-launcher.ps1`.
- **AppUserModelID (не удалять):** GUI перед `tk.Tk()` задаёт `SetCurrentProcessExplicitAppUserModelID("Sunpole.cdrDSave")`, окно обновлений — `Sunpole.cdrDSave.Updater`; без этого Windows группирует `pythonw.exe` под чужим закреплённым ярлыком и показывает чужую иконку в панели задач.
- **npm:** `cdrdsave` (Node ESM, только встроенные модули, `"os": ["win32"]`, Node >=18): `gui`, `convert`, напрямую `<file.cdr> <version>`,
  `update [--check|--json|--gui]`, `--version`, `--help`. Публикация — только по решению владельца; версия в `package.json` = `VERSION.txt`.
- **Обновления:** сеть только по явному действию; git-клон — `fetch` + `merge --ff-only` (при грязном дереве/расхождении отказ);
  npm-установка — `npm view cdrdsave version` + `npm install -g cdrdsave@latest`; ручная копия — только ссылка.
  Токены не читать/не хранить/не печатать. Без фоновых проверок и телеметрии.

## Правила

- **Сначала чтение, потом правки.** Изменения — только в согласованной области; чужие файлы и конфиги не трогать.
- **Секреты.** Личные секреты из корневого `AGENTS.md` (раздел 3.1) и любые пароли, токены, ключи, `.env`,
  `AI\private` не открывать, не копировать, не писать в код, тесты, отчёты, коммиты. Не печатать `npm config`, git credentials и т. п.
- **Сеть и зависимости.** Движок и GUI не звонят в сеть; сеть — только в updater по явному действию пользователя. Новые runtime-зависимости
  (pip/npm) — только с согласия владельца; сейчас их нет. GitHub Actions не использовать без решения владельца (сейчас нет).
- **Текст CDR не логировать и не хранить.** В `%APPDATA%\cdrdsave\settings.json` — только пути последних 10 файлов и последняя версия;
  журнал — технические шаги/пути без содержимого макета.
- **Оригинал CDR не изменять.** Перезапись результата — только подтверждение в GUI или `--force` в CLI.
- **Тесты до PASS.** После правок: `python -m unittest discover -s tests -v` (сейчас 10/10 PASS),
  `python -m py_compile src/cdrdsave.py src/cdrdsave_update.py gui/cdrdsave_gui.pyw`, `node --check bin/cdrdsave.mjs`,
  при необходимости `./scripts/build-launcher.ps1`, `npm pack --dry-run`; фиксируй точный результат в `docs/VERIFICATION.md` / `CHANGELOG.md`.
- **Версии.** Источник истины — `VERSION.txt`; синхронизируй `package.json`, `CHANGELOG.md`, `README.md` (бейдж версии и статус), `docs/VERIFICATION.md`.
- **Честность.** Не выдавать эвристику/подмену за гарантию совместимости: подмена версии неофициальна, сложные макеты v27+ — только ручная проверка;
  запускатор не подписан и требует Python; ограничения обновлений фиксировать явно.
- **Git.** Работать в ветке; не делать `merge`, `rebase`, `reset --hard`, `force-push`, `git clean`; push и публикация npm/создание GitHub-репозитория —
  только по явному решению владельца. GitHub Actions — по умолчанию не использовать.
- **Удаление** — только по протоколу из корневого `AGENTS.md` (два предупреждения, подтверждения, Корзина). Не удалять временные файлы/папку `demo/`
  без решения владельца; старые `C:\Users\akits\Tools\cdr-downgrade` и `CDR Downgrade.lnk` — резерв.
- **Язык** — русский, простыми словами; в отчёте: что проверено, что изменено, что осталось, что требует решения владельца, изменённые файлы,
  коммиты, проверки, ограничения. В конце — строка модели:
  `Использована: DeepSeek V4.1 Flash 1214 · усилие неизвестно | Рекомендована: недоступно — список моделей в этой сессии не проверялся.`
