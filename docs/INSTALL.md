# Установка cdrDSave с нуля

Пошаговая инструкция для пользователя, который впервые ставит cdrDSave на Windows. cdrDSave — **локальная** программа: она пересохраняет CDR версии 27+ в старые версии через установленный у вас CorelDRAW; в интернете ничего не конвертируется.

## 1. Что нужно

| Компонент | Обязательно? | Зачем / проверка |
|---|---|---|
| Windows 10/11 (x64) | Да | Проверено на Windows 11 Pro (1920×1080); Windows 10 предполагается, но отдельно не проверялась |
| Python 3.10+ с Tkinter | Да | Проверено на Python 3.14.10 (Tk 9.0.4). Проверка: `python --version` и `python -c "import tkinter; print(tkinter.TkVersion)"` |
| CorelDRAW 2024 (v25), установленный и лицензированный | Да | Именно он открывает копию CDR и сохраняет её. Проверено на 25.2.1.313. Проверка COM: `[Type]::GetTypeFromProgID('CorelDRAW.Application.25')` — должна вернуть тип, не пусто |
| PowerShell 5.1+ или PowerShell 7 | Да | Встроен в Windows; нужен движку для COM-автоматизации и установщику ярлыка |
| Node.js 18+ | Только для npm-команды `cdrdsave` | Не нужен для `cdrDSave.exe` и запуска из исходников. Проверено на Node 26.14.0 / npm 11.21.3 |
| .NET Framework 4.x (`csc.exe`) | Только для пересборки `cdrDSave.exe` | Встроен в Windows 10/11; готовый `cdrDSave.exe` уже лежит в репозитории и Release |
| Администратор | Не нужен для cdrDSave | Python/CorelDRAW могут требовать права при своей установке |

**Что НЕ нужно:** pip-пакеты, `git` (если скачать ZIP), аккаунт GitHub, аккаунт npm, CorelDRAW 27+ для работы, интернет при конвертации. Python runtime пока **не встроен** в `cdrDSave.exe` — это запланировано в [ROADMAP.md](ROADMAP.md).

**Чего НЕТ в комплекте:** самого CorelDRAW (это платный продукт Corel; нужна ваша лицензия) и веб-версии/онлайн-конвертера. Работать можно только на Windows-ПК, где установлен CorelDRAW 2024 (v25); удалённый рабочий стол к такому ПК технически возможен, но это не онлайн-сервис.

## 2. Установите зависимости

1. **Python 3.10+**: скачайте с <https://www.python.org/downloads/windows/>, при установке включите **«Add python.exe to PATH»** и компонент **Tcl/Tk** (обычно уже включён).
2. **CorelDRAW 2024 (v25)**: установите и хотя бы раз запустите, чтобы зарегистрировался COM. Если у вас другая версия CorelDRAW — текущая 0.2.2 официально её не поддерживает (см. [ROADMAP.md](ROADMAP.md)).
3. **Node.js 18+** — только если планируете ставить/запускать через npm (`npm install -g cdrdsave`).

Проверка в PowerShell:

```powershell
python --version
python -c "import tkinter; print('Tk', tkinter.TkVersion)"
[Type]::GetTypeFromProgID('CorelDRAW.Application.25') | Select-Object FullName
```

Если последняя команда ничего не вывела — CorelDRAW 2024 не установлен или его COM не зарегистрирован; без него конвертация невозможна.

## 3. Установите cdrDSave — выберите один способ

### Способ A. Через `cdrDSave.exe` и `install.ps1` (рекомендуется, Node не нужен)

1. Скачайте полный репозиторий: кнопка **Code → Download ZIP** на <https://github.com/sunpole/cdrDSave> или `git clone https://github.com/sunpole/cdrDSave.git`.
2. Распакуйте в постоянную папку, например `C:\Tools\063_cdrDSave`. **Не скачивайте только один `cdrDSave.exe`**: это лаунчер, ему нужны соседние папки `src/`, `gui/`, `assets/` и `VERSION.txt`.
3. В PowerShell из папки проекта:

```powershell
cd C:\Tools\063_cdrDSave
.\scripts\install.ps1
```

Скрипт проверит Python 3.10+, `pythonw.exe` и COM `CorelDRAW.Application.25`, затем создаст ярлык `%USERPROFILE%\Tools\cdrDSave.lnk` → `cdrDSave.exe`. Файлы никуда не копируются; папку проекта не перемещайте. Ярлык на рабочий стол:

```powershell
.\scripts\install.ps1 -ShortcutPath "$env:USERPROFILE\Desktop\cdrDSave.lnk"
```

Запуск: двойной щелчок по `cdrDSave.exe` или ярлыку. Окно консоли не появляется.
`cdrDSave.exe --update` открывает окно обновлений; `--version` и `--help` показывают короткое сообщение.

### Способ B. Из публичного npm (нужен Node.js 18+)

```powershell
npm install -g cdrdsave@0.2.2
cdrdsave
```

Python 3.10+ и CorelDRAW 25 всё равно нужны. Пакет только для Windows (`"os": ["win32"]`). Команда ставится в глобальный префикс npm (обычно `%APPDATA%\npm\cdrdsave.cmd`). Если `cdrdsave` не находится — проверьте, что `%APPDATA%\npm` есть в `PATH`, или запустите `npx cdrdsave@0.2.2`.

Альтернатива без registry: `npm install -g github:sunpole/cdrDSave` (публичный репозиторий, авторизация не нужна).

### Способ C. Напрямую из исходников (без установки)

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd 063_cdrDSave
pythonw gui\cdrdsave_gui.pyw
# или терминал:
python src\cdrdsave.py "C:\art\layout.cdr" 24 -o "C:\art\layout_v24.cdr"
```

### Для разработчиков/контрибьюторов

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
python -m unittest discover -s tests -v
python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw
node --check bin\cdrdsave.mjs
.\scripts\build-launcher.ps1
```

Подробнее: [CONTRIBUTING.md](../CONTRIBUTING.md), [ARCHITECTURE.md](ARCHITECTURE.md), [VERIFICATION.md](VERIFICATION.md).

## 4. Первый запуск и работа

1. **«Выбрать…»** — выберите исходный CDR версии 27+ (рядом покажется определённая версия, например `v27.0`).
2. Выберите целевую версию: плитка **24 / 19 / 16** или меню **«Другая версия ▾»** (25–11).
3. Путь сохранения подставляется автоматически: `<имя>_v<версия>.cdr` рядом с исходником. **«Обзор…»** — другое место, **«Рядом с исходником»** — вернуть умолчание.
4. **«Пересохранить в CDR N»** — прогресс 0–100% по реальным этапам и фактическое время; результат проверяется повторным открытием в CorelDRAW 25. **«Показать в папке»** открывает Проводник с файлом.
5. Справа — последние 10 файлов (нажатие открывает снова, отсутствующие помечаются, **«Очистить историю»** спрашивает подтверждение). Внизу — **«Журнал»** и **«Обновления»**.

CLI:

```powershell
cdrdsave convert "C:\art\layout.cdr" 24 -o "C:\art\layout_v24.cdr"
cdrdsave "C:\art\layout.cdr" 16
python src\cdrdsave.py "C:\art\layout.cdr" 19 -o "C:\art\layout_v19.cdr"
```

Существующий выходной файл не перезаписывается без подтверждения в GUI или `--force` в CLI. Исходный CDR никогда не изменяется.

## 5. Обновления

- Кнопка **«Обновления»** в GUI или `cdrDSave.exe --update` — окно проверки/установки.
- `cdrdsave update --check` / `cdrdsave update` — из терминала (после npm-установки).
- `python src\cdrdsave_update.py --check|--apply` — без npm.
- Каналы: git-клон обновляется с публичного GitHub (`fetch` + `merge --ff-only`); глобальная npm-установка — через `npm install -g cdrdsave@latest`. Ручная/переносимая копия получает только ссылку на Releases.
- Сеть используется только по явному действию; фоновых проверок и телеметрии нет; токены не читаются и не хранятся. После обновления перезапустите программу.

## 6. Если что-то не работает

| Симптом | Что проверить / сделать |
|---|---|
| `python` или `pythonw.exe` не найдены | Переустановите Python с «Add python.exe to PATH»; проверьте `Get-Command pythonw.exe`. Для запускатора можно задать `CDRDSAVE_PYTHONW`, для npm-обёртки — `CDRDSAVE_PYTHONW` / `CDRDSAVE_PYTHON` |
| COM `CorelDRAW.Application.25` не найден | Установлен ли именно CorelDRAW 2024 (v25)? Запустите его один раз вручную и повторите проверку `[Type]::GetTypeFromProgID(...)` |
| Конвертация зависает/таймаут | Закройте модальные окна CorelDRAW (например, замену шрифтов), дождитесь завершения предыдущей операции, проверьте **«Журнал»** |
| `cdrdsave` не распознаётся | `%APPDATA%\npm` не в PATH или пакет не установлен; проверьте `npm ls -g --depth=0`, `npm prefix -g`; запустите `npx cdrdsave@0.2.2` |
| npm пишет `EBADPLATFORM`/`os` | Пакет только для Windows (`win32`); на Linux/macOS cdrDSave не поддерживается |
| Файл открылся, но «поехал» дизайн/шрифты | Ограничение метода: подмена версии неофициальна. Сложные макеты v27+ с новыми эффектами могут не открыться или потерять оформление; проверяйте результат. Гарантированное сохранение без потерь — только CorelDRAW не ниже исходной версии |
| Иконка в панели задач не обновилась | Убедитесь, что запущен `cdrDSave.exe` из проекта 0.2.2+ (с AppUserModelID) и ярлык ведёт на него; при необходимости пересоздайте ярлык `scripts/install.ps1` и перезапустите Проводник |
| Нужно изолировать историю | Задайте `CDRDSAVE_SETTINGS` (или `CDR_DOWNGRADE_SETTINGS`) на отдельный JSON-файл до запуска |
| Антивирус/SmartScreen ругается на exe | `cdrDSave.exe` не подписан (сертификата нет). Соберите его сами `.\scripts\build-launcher.ps1` или сверьте SHA-256 с Release |

## 7. Удаление и приватность

- Удалить ярлык: `.\scripts\install.ps1 -Uninstall` (только ярлык в `%USERPROFILE%\Tools\cdrDSave.lnk`; файлы проекта не трогаются) или вручную.
- Удалить npm-версию: `npm uninstall -g cdrdsave`.
- Удалить историю и настройки: `%APPDATA%\cdrdsave\settings.json` (хранятся только пути последних 10 файлов и последняя версия; содержимое макетов не пишется).
- Секреты, токены и CDR-файлы никуда не отправляются. Подробности — в [SECURITY.md](../SECURITY.md).

## 8. Ограничения

- Поддерживается только CorelDRAW 2024 (v25); поддержка любых версий CorelDRAW — в планах [ROADMAP.md](ROADMAP.md) (отложено, не декабрь 2026).
- Онлайн-версии нет: только локальный Windows-ПК (или удалённый рабочий стол к нему) с установленным CorelDRAW.
- Подмена версии неофициальна; проверяйте внешний вид, текст, шрифты и эффекты результата.
- Запускатор не подписан. Полный список ограничений — в [README.md](../README.md#limitations-and-honesty) и [VERIFICATION.md](VERIFICATION.md).
