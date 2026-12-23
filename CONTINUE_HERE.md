# CONTINUE_HERE — 063_cdrDSave

## Состояние на 23.12.2026

- Проект создан по решению владельца: локальная утилита `cdr-downgrade` перенесена копированием
  из `C:\Users\akits\Tools\cdr-downgrade` в `E:\!CODE_CLUB\2026\063_cdrDSave` (номер **063**,
  GitHub `sunpole/cdrDSave`, PRIVATE, ветка `main`). Исходная папка в `Tools` оставлена
  резервом и не удалялась.
- Файлы: `cdrdsave.py` (движок), `cdrdsave_gui.pyw` (тёмная Tkinter-оболочка),
  `README.md`, `AGENTS.md`, `assets/*`, `.gitignore`.
- Проверено 23.12.2026: `python -m py_compile cdrdsave.py cdrdsave_gui.pyw` OK; тест прогресса
  движка PASS (события 1→100 монотонны); сценарный GUI-тест 8 групп PASS; реальные выходы
  `SUMMIT_240х330х100.cdr` v27.3 → v24 / v19 / v16 открываются в CorelDRAW 25
  (1 страница, 27 объектов, превью совпадает); запуск ярлыком через `pythonw.exe` проверен.
- Рабочий ярлык для пользователя: `C:\Users\akits\Tools\cdrDSave.lnk` (запускает
  `E:\!CODE_CLUB\2026\063_cdrDSave\cdrdsave_gui.pyw` через `pythonw.exe`, без консоли).
- Настройки/история: `%APPDATA%\cdrdsave\settings.json` (только пути и последняя версия).
- Регистрация: `AI\docs\PROJECTS.md`, `AI\docs\MIGRATION_MAP.md`, `AI\docs\ACTIVE_WORK.md`;
  отчёт uMigration — `docs/NEW_PROJECT_063_CDRDSAVE_2026-12-23.md` (ветка/PR).
- Следующий свободный номер в 2026 — **064** (проверить по `PROJECTS.md`).

## Что осталось / ограничения

- Независимая приёмка и масштаб 125–150% не проверялись; контролируемый тест отказа CorelDRAW
  не оформлен. Подмена версии неофициальна; сложные макеты v27+ проверять вручную.
- Старую папку `C:\Users\akits\Tools\cdr-downgrade` и старый ярлык `CDR Downgrade.lnk`
  можно архивировать/убрать только по протоколу удаления и решению владельца.
