# ClipStash — Copy. Collect. Paste all.

[English](#english) | [Русский](#русский)

---

## English

A minimal clipboard **accumulator** for Windows. Copy multiple snippets in a row, then paste them **all at once**. Global hotkeys, a simple GUI (CustomTkinter) with light/dark/System theme, RU/EN language switch, and a system tray menu.

> Tip: run as **Administrator** for reliable global hotkeys (the `keyboard` library may need elevated permissions on Windows).

### Features

* Accumulate text from the system clipboard automatically while *Collect* is ON
* One‑shot paste of the **joined** content (and keep it in the clipboard afterward)
* **Clear & restore**: empty the list and restore the clipboard content it had before the first joined paste
* Global hotkeys (configurable in code)
* Minimal GUI (CustomTkinter): light/dark/System theme, RU/EN language
* System tray with context menu (show / toggle / quit)

### Hotkeys

| Hotkey         | Action                           |
| -------------- | -------------------------------- |
| `Ctrl+Alt+Q`   | Toggle collect mode              |
| `Ctrl+Alt+E`   | Paste joined (keep in clipboard) |
| `Ctrl+Alt+W`   | Clear items & restore clipboard  |
| `Ctrl+Alt+R`   | Paste joined & clear             |
| `Ctrl+Alt+Esc` | Quit                             |

### Install

```powershell
# In VS Code terminal (PowerShell), inside the project folder
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Run

```powershell
python .\clipstash_gui.py
```

### How it works (short)

* While **Collect** is ON, every new clipboard text (that differs from the previous one) is appended to the list.
* **Paste joined** concatenates all collected items using the `JOINER` (default: newline), copies the result to the system clipboard, and simulates `Ctrl+V`.
* **Clear & restore** empties the list and restores the clipboard content that was captured before the first joined paste.

### Roadmap

* WinAPI clipboard listener (`pywin32`) instead of polling
* Custom joiner control in GUI
* Window exclusions (don’t collect from password managers)
* Support for non‑text formats (files / images)

### Requirements

See `requirements.txt` for Python dependencies used by the app (install with `pip install -r requirements.txt`).

### License

MIT (see `LICENSE`).

---

## Русский

Минималистичный **накопитель** буфера обмена для Windows. Копируйте подряд несколько фрагментов, затем вставляйте их **одним махом**. Глобальные горячие клавиши, простое GUI (CustomTkinter) со светлой/тёмной/System темой, переключение языка RU/EN и меню в трее.

> Совет: запускайте от имени **Администратора** — для стабильного перехвата глобальных хоткеев (библиотека `keyboard` на Windows часто требует права повышенного уровня).

### Возможности

* Автосбор текста из системного буфера, пока режим **Сбор** включён
* Одноразовая вставка **склеенного** содержимого (результат остаётся в буфере)
* **Очистить и восстановить**: очистка списка и возврат содержимого буфера, которое было до первой «вставки склейки»
* Глобальные горячие клавиши (меняются в коде)
* Мини‑GUI (CustomTkinter): светлая/тёмная/System тема, RU/EN
* Иконка в трее с контекстным меню (раскрыть / вкл‑выкл / выйти)

### Горячие клавиши

| Комбинация     | Действие                                        |
| -------------- | ----------------------------------------------- |
| `Ctrl+Alt+Q`   | Вкл/выкл режим сбора                            |
| `Ctrl+Alt+E`   | Вставить склейку (оставить её в буфере)         |
| `Ctrl+Alt+W`   | Очистить элементы и восстановить исходный буфер |
| `Ctrl+Alt+R`   | Вставить и сразу очистить                       |
| `Ctrl+Alt+Esc` | Выход из приложения                             |

### Установка

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Запуск

```powershell
python .\clipstash_gui.py
```

### Как это работает (кратко)

* Пока **Сбор** включён, каждый новый текст из буфера (отличающийся от предыдущего) добавляется в список.
* **Вставить склейку** — склеивает все элементы через `JOINER` (по умолчанию: перевод строки), копирует результат в системный буфер и имитирует `Ctrl+V`.
* **Очистить и восстановить** — очищает список и возвращает содержимое буфера, зафиксированное до первой «вставки склейки».

### Дорожная карта

* Слушатель буфера через WinAPI (`pywin32`) вместо опроса
* Настройка разделителя `JOINER` прямо из интерфейса
* Исключения по окнам (не собирать из менеджеров паролей)
* Поддержка нетекстовых форматов (файлы / изображения)

### Зависимости

Список Python‑зависимостей — в `requirements.txt` (установка: `pip install -r requirements.txt`).

### Лицензия

MIT (см. `LICENSE`).
