# Tux Desktop Pet 1.0

**[Скачать ZIP / Download ZIP](https://github.com/frdhuv80/tux-desktop-pet/releases/download/v1.0/tux-desktop-pet.zip)**

## Запуск / Quick start

Установка из папки со скачанным ZIP / Install from the folder containing the downloaded ZIP:

```bash
mkdir -p ~/.local/share
unzip -o tux-desktop-pet.zip -d ~/.local/share
```

Запуск из любой папки в сессии Hyprland / Launch from any directory in a Hyprland session:

```bash
bash ~/.local/share/tux-desktop-pet/start.sh
```

## Русский

Tux — пингвин для рабочего стола Hyprland с оригинальными анимациями v38. Он гуляет, лазает по стенам, приносит мяч и ловит рыбу. Когда игра показывает победу, Tux подпрыгивает и машет крыльями. При поражении он падает на спину от смеха.

Для запуска нужны Quickshell (`qs`), Python 3, `grim`, `hyprctl` и Tesseract со словарём языка игры. Для русского и английского установи `rus` и `eng`. В NixOS скрипт может загрузить зависимости через `nix-shell`.

Tesseract читает надписи на экране локально. Список фраз находится в `outcomes.txt`. Пока результат остаётся на экране, реакция срабатывает один раз. Короткая надпись может исчезнуть до следующей проверки. После настройки горячих клавиш нажми **Win + Alt + B** для мяча или **Win + Alt + F** для рыбки. Подними рыбку мышью или подними курсор над пингвином, когда он несёт мяч.

## English

Tux is a desktop penguin for Hyprland with the original v38 animations. He walks, climbs walls, fetches a ball and catches fish. When a game displays a victory banner, Tux jumps and flaps his wings. When you lose, he falls over laughing.

You need Quickshell (`qs`), Python 3, `grim`, `hyprctl` and Tesseract with a language pack for your game. Install `eng` and `rus` for English and Russian. On NixOS the launcher can load dependencies through `nix-shell`.

Tesseract reads on-screen text locally. The phrase list is in `outcomes.txt`. A result banner triggers one reaction while it stays on screen. Brief messages can disappear between scans. After configuring the shortcuts, press **Win + Alt + B** for the ball or **Win + Alt + F** for the fish. Drag a fish up for him to catch, or raise your cursor while he carries the ball.

## Горячие клавиши / Keyboard shortcuts

Выбери блок для своего формата конфигурации Hyprland. Если эти сочетания уже привязаны к старой версии, обнови путь в существующих строках. После сохранения выполни `hyprctl reload`.

Choose the block matching your Hyprland configuration format. If the shortcuts already point to an older version, update the paths in those bindings. Save and run `hyprctl reload`.

**Hyprland Lua**

```lua
hl.bind("SUPER + ALT + B", hl.dsp.exec_cmd("python3 ~/.local/share/tux-desktop-pet/toy.py ball"))
hl.bind("SUPER + ALT + F", hl.dsp.exec_cmd("python3 ~/.local/share/tux-desktop-pet/toy.py fish"))
```

**hyprland.conf**

```ini
bind = SUPER ALT, B, exec, python3 ~/.local/share/tux-desktop-pet/toy.py ball
bind = SUPER ALT, F, exec, python3 ~/.local/share/tux-desktop-pet/toy.py fish
```

## Команды / Commands

| Русский | English | Команда / Command |
| --- | --- | --- |
| Запустить пингвина | Start Tux | `bash ~/.local/share/tux-desktop-pet/start.sh` |
| Посмотреть обе реакции | Preview both reactions | `bash ~/.local/share/tux-desktop-pet/start.sh --demo` |
| Проверить захват экрана и OCR | Check screen capture and OCR | `bash ~/.local/share/tux-desktop-pet/start.sh --check` |
| Добавить мяч | Spawn a ball | `python3 ~/.local/share/tux-desktop-pet/toy.py ball` |
| Добавить рыбу | Spawn a fish | `python3 ~/.local/share/tux-desktop-pet/toy.py fish` |
| Выбрать языки распознавания | Select OCR languages | `TUX_OCR_LANGS=eng+rus bash ~/.local/share/tux-desktop-pet/start.sh` |
| Остановить пингвина | Stop Tux | `Ctrl+C` |
