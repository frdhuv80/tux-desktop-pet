# Tux Desktop Pet 1.1

**Тукс превращает окна Hyprland в платформы.** Он читает их геометрию через `hyprctl`, бегает по верхним краям и перепрыгивает с окна на окно в погоне за мячом. После настройки горячих клавиш вызови мяч через **Win + Alt + B**.

**Tux turns Hyprland windows into platforms.** He reads their geometry through `hyprctl`, runs along their top edges, and jumps from window to window while chasing the ball. Once the shortcut is configured, press **Win + Alt + B** to spawn it.

**[Скачать ZIP / Download ZIP](https://github.com/frdhuv80/tux-desktop-pet/releases/download/v1.1/tux-desktop-pet.zip)**

## Запуск / Quick start

Из GitHub / From GitHub (requires Git and Python 3):

```bash
git clone https://github.com/frdhuv80/tux-desktop-pet.git
cd tux-desktop-pet
bash install.sh
```

Из скачанного ZIP / From the downloaded ZIP:

```bash
unzip tux-desktop-pet.zip
bash tux-desktop-pet/install.sh
```

Установщик копирует приложение и все кадры в `~/.local/share/tux-desktop-pet/`. При установке из клона кадры извлекаются из комплектного ZIP автоматически. `sudo` не нужен. Зависимости устанавливаются отдельно; установщик не меняет конфигурацию Hyprland.

The installer copies the app and every sprite frame to `~/.local/share/tux-desktop-pet/`. When installing from a clone, frames are extracted automatically from the bundled ZIP. No `sudo` needed. Install dependencies separately; the installer does not modify Hyprland configuration.

Запуск из любой папки в сессии Hyprland / Launch from any directory in a Hyprland session:

```bash
bash ~/.local/share/tux-desktop-pet/start.sh
```

## Русский

Tux — пингвин для рабочего стола Hyprland. Он гуляет, лазает по стенам, приносит мяч и ловит рыбу. Когда игра показывает победу, Tux подпрыгивает и машет крыльями. При поражении он падает на спину от смеха.

Для запуска нужны Quickshell (`qs`), Python 3, `grim`, `hyprctl` и Tesseract со словарём языка игры. Для русского и английского установи `rus` и `eng`. В NixOS скрипт может загрузить зависимости через `nix-shell`.

Tesseract читает надписи на экране локально. Список фраз находится в `outcomes.txt`. Пока результат остаётся на экране, реакция срабатывает один раз. Короткая надпись может исчезнуть до следующей проверки. После настройки горячих клавиш нажми **Win + Alt + B** для мяча или **Win + Alt + F** для рыбки. Подними рыбку мышью или подними курсор над пингвином, когда он несёт мяч.

## English

Tux is a desktop penguin for Hyprland. He walks, climbs walls, fetches a ball and catches fish. When a game displays a victory banner, Tux jumps and flaps his wings. When you lose, he falls over laughing.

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

## Обновление / Updating

В папке клона / Inside your clone:

```bash
git pull --ff-only
bash install.sh
```

Затем перезапусти Tux. Существующие `outcomes.txt` и `games.json` сохраняются; новые стандартные варианты записываются рядом как `outcomes.txt.dist` и `games.json.dist`. Свои изменения вноси в установленную копию, чтобы они не мешали `git pull`. Для обновления из ZIP распакуй его в отдельную папку и запусти её `install.sh`.

Restart Tux afterwards. Existing `outcomes.txt` and `games.json` are preserved; new defaults are saved alongside them as `outcomes.txt.dist` and `games.json.dist`. Edit the installed copies so your changes do not conflict with `git pull`. To update from a ZIP, extract it into a separate folder and run its `install.sh`.

## Свои фразы / Custom phrases

Открой `~/.local/share/tux-desktop-pet/outcomes.txt`. Добавляй фразы победы в существующий раздел `[win]`, поражения — в `[loss]`. Одна надпись на строку, без кавычек, комментариев и разделителей. Это фразы **на экране игры**, а не реплики пингвина. Пример формата:

Open `~/.local/share/tux-desktop-pet/outcomes.txt`. Add victory banners under the existing `[win]` section and defeat banners under `[loss]`. One phrase per line, without quotes, comments or separators. These are **on-screen game banners**, not dialogue for Tux. Format example:

```ini
[win]
Victory
Наша команда победила
[loss]
Defeat
Наша команда проиграла
```

Копируй реальную надпись из своей игры и перезапускай Tux после изменений. Например, в Dota 2 победа Radiant или Dire сама по себе не говорит, выиграл ли ты: не добавляй обе команды в `[win]`. Для игры без текстового баннера результата потребуется другой способ определения исхода. Ник игрока не нужен: публичная версия реагирует только на победы и поражения.

Use the actual banner text from your game and restart Tux after editing. For example, a Radiant or Dire victory in Dota 2 does not by itself identify your team's result: do not put both under `[win]`. Games without a text result banner need a different detection method. No player nickname is required: the public version reacts only to wins and losses.

## Языки OCR / OCR languages

`~/.local/share/tux-desktop-pet/games.json` задаёт языки, а не профили отдельных игр. Минимальный пример / contains language settings, not per-game profiles. Minimal example:

```json
{
  "languages": ["eng", "rus"]
}
```

Для другого языка нужен соответствующий словарь Tesseract и фразы в `outcomes.txt`. Посмотреть установленные словари: `tesseract --list-langs`. Явно выбрать языки можно так (пример для английского и немецкого):

Other languages require the corresponding Tesseract language pack and phrases in `outcomes.txt`. List installed packs with `tesseract --list-langs`. To explicitly select languages (English and German in this example):

```bash
TUX_OCR_LANGS=eng+deu bash ~/.local/share/tux-desktop-pet/start.sh
```

В NixOS комплектный `shell.nix` предоставляет `eng` и `rus`; для дополнительных языков добавь их словари в окружение. / On NixOS, the bundled `shell.nix` provides `eng` and `rus`; add other language packs to your environment as needed.

## Автозапуск / Autostart

Добавь **один** подходящий блок в конфигурацию Hyprland. Он запустит Tux при следующем входе. / Add **one** matching block to your Hyprland configuration. Tux will start on your next login.

**hyprland.conf**

```ini
exec-once = bash ~/.local/share/tux-desktop-pet/start.sh
```

**Hyprland Lua**

```lua
hl.on("hyprland.start", function()
    hl.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh")
end)
```

Если автозапуск уже настроен, замени старую строку, чтобы не запускать две копии. / If autostart is already configured, replace the old entry to avoid starting two instances.
