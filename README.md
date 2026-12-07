# Tux Desktop Pet 1.1

[Русский](https://github.com/frdhuv80/tux-desktop-pet/blob/main/README.ru.md)

![Preview of the Tux victory animation](https://raw.githubusercontent.com/frdhuv80/tux-desktop-pet/main/tux-victory.gif)

**Tux turns Hyprland windows into platforms.** He reads their geometry through `hyprctl`, runs along their top edges, and jumps from window to window while chasing the ball. Once the shortcut is configured, press **Win + Alt + B** to spawn it.

**[Download ZIP](https://github.com/frdhuv80/tux-desktop-pet/releases/download/v1.1/tux-desktop-pet.zip)**

## Quick start

Running Tux in Hyprland requires Bash, Python 3, Quickshell (`qs`), `hyprctl`, `grim`, and Tesseract with the language packs you need (`eng` and `rus` for English and Russian). Install Git for the clone route or `unzip` for the ZIP route. On NixOS, the launcher can load dependencies through `nix-shell` when needed.

From GitHub:

```bash
git clone https://github.com/frdhuv80/tux-desktop-pet.git
cd tux-desktop-pet
bash install.sh
```

From the downloaded ZIP:

```bash
unzip tux-desktop-pet.zip
bash tux-desktop-pet/install.sh
```

The installer copies the app and every sprite frame to `~/.local/share/tux-desktop-pet/`. When installing from a clone, frames are extracted automatically from the bundled ZIP. No `sudo` needed. Install dependencies separately; the installer does not modify Hyprland configuration.

Launch from any directory in a Hyprland session:

```bash
bash ~/.local/share/tux-desktop-pet/start.sh
```

## Features

Tux is a desktop penguin for Hyprland. He walks, climbs walls, fetches a ball and catches fish. When a game displays a victory banner, Tux jumps and flaps his wings. When you lose, he falls over laughing.

Tesseract reads on-screen text locally. The phrase list is in `outcomes.txt`. A result banner triggers one reaction while it stays on screen. Brief messages can disappear between scans. After configuring the shortcuts, press **Win + Alt + B** for the ball or **Win + Alt + F** for the fish. Drag a fish up for him to catch, or raise your cursor while he carries the ball.

## Keyboard shortcuts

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

## Commands

| Action | Command |
| --- | --- |
| Start Tux | `bash ~/.local/share/tux-desktop-pet/start.sh` |
| Preview both reactions | `bash ~/.local/share/tux-desktop-pet/start.sh --demo` |
| Check screen capture and OCR | `bash ~/.local/share/tux-desktop-pet/start.sh --check` |
| Spawn a ball | `python3 ~/.local/share/tux-desktop-pet/toy.py ball` |
| Spawn a fish | `python3 ~/.local/share/tux-desktop-pet/toy.py fish` |
| Select OCR languages | `TUX_OCR_LANGS=eng+rus bash ~/.local/share/tux-desktop-pet/start.sh` |
| Stop Tux | `Ctrl+C` |

## Updating

Inside your clone:

```bash
git pull --ff-only
bash install.sh
```

Restart Tux afterwards. Existing `outcomes.txt` and `games.json` are preserved; new defaults are saved alongside them as `outcomes.txt.dist` and `games.json.dist`. Edit the installed copies so your changes do not conflict with `git pull`. To update from a ZIP, extract it into a separate folder and run its `install.sh`.

## Custom phrases

Open `~/.local/share/tux-desktop-pet/outcomes.txt`. Add victory banners under the existing `[win]` section and defeat banners under `[loss]`. One phrase per line, without quotes, comments or separators. These are **on-screen game banners**, not dialogue for Tux. Format example:

```ini
[win]
Victory
Наша команда победила
[loss]
Defeat
Наша команда проиграла
```

Use the actual banner text from your game and restart Tux after editing. For example, a Radiant or Dire victory in Dota 2 does not by itself identify your team's result: do not put both under `[win]`. Games without a text result banner need a different detection method. No player nickname is required: the public version reacts only to wins and losses.

## OCR languages

`~/.local/share/tux-desktop-pet/games.json` contains language settings, not per-game profiles. Minimal example:

```json
{
  "languages": ["eng", "rus"]
}
```

Other languages require the corresponding Tesseract language pack and phrases in `outcomes.txt`. List installed packs with `tesseract --list-langs`. To explicitly select languages (English and German in this example):

```bash
TUX_OCR_LANGS=eng+deu bash ~/.local/share/tux-desktop-pet/start.sh
```

On NixOS, the bundled `shell.nix` provides `eng` and `rus`; add other language packs to your environment as needed.

## Autostart

Add **one** matching block to your Hyprland configuration. Tux will start on your next login.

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

If autostart is already configured, replace the old entry to avoid starting two instances.
