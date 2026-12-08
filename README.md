# Tux Desktop Pet 1.2.1

[Русский](https://github.com/trinadcatyi/tux-desktop-pet/blob/main/README.ru.md)

![Tux sitting](https://raw.githubusercontent.com/trinadcatyi/tux-desktop-pet/main/tux-sitting.png)

**Meet Tux — an interactive desktop pet for Hyprland with its own personality.**

**[Download ZIP](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.2.1/tux-desktop-pet.zip)**

## Features

- **A lively desktop companion.** Tux walks, runs, jumps between windows, climbs walls and falls asleep.
- **Play together.** Throw a ball for him to fetch, or give him a fish to catch and eat.
- **Game reactions.** He celebrates your victories and falls over laughing when you lose or die in a game.
- **Over 2,000 recognition phrases.** Supports customizable, multilingual game messages.
- **Local recognition.** Game text is processed on your computer, and automatic reactions are limited to supported active game windows.
- **Laser eyes.** Tux has a fiery side, too.

After setting up the shortcuts, press **Win + Alt + B** to summon a ball or **Win + Alt + F** for a fish.

## Quick start

Running Tux in Hyprland requires Bash, Python 3, Quickshell (`qs`), `hyprctl`, `grim`, and Tesseract with the language packs you need (`eng` and `rus` for English and Russian). The clone route needs Git and an internet connection. The ZIP installation below uses Python 3; no separate unzip utility is required. On NixOS, the launcher can load dependencies through `nix-shell` when needed.

### Option 1 — Install from GitHub

```bash
git clone https://github.com/trinadcatyi/tux-desktop-pet.git
cd tux-desktop-pet
bash install.sh
```

### Option 2 — Install from the downloaded ZIP

Open a terminal in the folder where you saved `tux-desktop-pet.zip` (often `~/Downloads`).

```bash
bash -c 'set -e; archive="$PWD/tux-desktop-pet.zip"; work="$(mktemp -d)"; cd "$work"; python3 -m zipfile -e "$archive" .; bash tux-desktop-pet/install.sh'
```

The installer copies the app and every sprite frame to `~/.local/share/tux-desktop-pet/`. When installing from a clone, the installer downloads the published v1.2 ZIP from GitHub Releases and verifies it before extracting the frames. The extracted ZIP can be installed offline. No `sudo` needed. Install dependencies separately; the installer does not modify Hyprland configuration.

### Launch Tux

Run from any directory inside your Hyprland session:

```bash
bash ~/.local/share/tux-desktop-pet/start.sh
```

<details>
<summary>Optional: verify the ZIP (SHA-256)</summary>

Download [SHA256SUMS.txt](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.2.1/SHA256SUMS.txt) and `tux-desktop-pet.zip` into the same folder. Open a terminal in that folder and run:

```bash
sha256sum -c SHA256SUMS.txt
```

If you see `tux-desktop-pet.zip: OK`, the archive matches the published checksum. If verification fails, download the ZIP again from GitHub Releases. This check is optional; the checksum file is not required for installation.

</details>

## Mouse controls

| Action | Control |
| --- | --- |
| Pick up or move Tux | Left-click and drag |
| Pet Tux | Right-click on him |
| Throw a toy | Left-click, drag and release the toy |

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

Stop the running pet first (press `Ctrl+C` in the terminal that launched it). Then, inside your clone:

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

Use the actual banner text from your game and restart Tux after editing. For example, a Radiant or Dire victory in Dota 2 does not by itself identify your team's result: do not put both under `[win]`. Games without a text result banner need a different detection method. No player nickname is required. Death messages are treated as loss events.

## OCR languages

`~/.local/share/tux-desktop-pet/games.json` configures OCR languages and optional additional game window classes. Minimal language configuration:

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

## Troubleshooting

**Tux misses a win or loss. How do I check screen capture?** Run the check from a terminal inside your Hyprland session.

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --check
```

If it reports a capture error, try `grim /tmp/tux-test.png` and check the error printed by `grim`. The check can report “no event” even when capture and OCR work, for example when no result banner is visible.

**My game's language is missing.** Run `tesseract --list-langs` in the environment where Tux runs. Install the language pack and add its code to `games.json`. If you set `TUX_OCR_LANGS`, include the code there too. Restart Tux and rerun `--check` to see the selected languages on the `OCR:` line.

**Tux will not jump onto a window.** Try two nearby windows at similar heights on the same monitor and active workspace. Keep their top edges visible and use **Win + Alt + B** with the cursor near an edge. If Tux still ignores the windows, use `hyprctl -j clients` to check that Hyprland lists them as mapped and visible.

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

## Game compatibility and reactions

The watcher reads only the focused supported game window (Sober/Roblox, Steam game classes, Minecraft, CS2 and Dota 2). Other games can be added using their exact `class` or `initialClass` from `hyprctl -j clients` in the optional `game_window_classes` array of the installed `games.json`; keep `languages`. Restart Tux after changes. All dictionary phrases can match within longer banners; ordinary in-game text can still cause false positives. New default phrases in `outcomes.txt.dist` are merged with your existing custom phrases. `--check` is a full-monitor diagnostic only. The clone installer uses the verified v1.2 asset only for unchanged sprite frames.

### Add a game manually

While the game is open, run:

```bash
hyprctl -j clients
```

Find the game's exact `class` or `initialClass`. Add that value to the optional array in your installed `games.json`. For example (replace `your-game-class` with the actual value):

```json
{
  "languages": ["eng", "rus"],
  "game_window_classes": ["your-game-class"]
}
```

Keep any other languages or game classes you already configured, and restart Tux.

**Busy Tux:** Sleep and other passive animations can be interrupted. Reactions may be delayed while Tux runs, climbs, flies, eats or plays. Up to eight pending events are retained; short-lived banners can be missed.

## License

Released under the [MIT License](LICENSE).

## v1.3 development preview

Game detection still scans the full focused game window by default. Steam game classes (`steam_app_<id>`) are supported, along with additional exact aliases for native and Proton games. Exact classes vary between launchers; inspect `hyprctl -j clients` to add yours. Detection is based on OCR text, not a guarantee for every game or HUD.

Optional crop (logical window-relative fractions, not pixels):

```json
{
  "game_window_classes": ["my-game"],
  "game_regions": {
    "cs2": [0.25, 0.1, 0.5, 0.3],
    "my-game": [0.2, 0.2, 0.6, 0.4]
  }
}
```

The four values are x, y, width, height, all between 0 and 1. The rectangle must fit within the window. Missing, null or invalid regions use the full window. Keys are case-insensitive. Regions don't automatically allow a non-game app; add its exact class to the allowlist. Restart the pet after edits. Passive idle/walk/sleep/look can be interrupted; active physics, wake/landing and toys finish first.

**Arch package recipe (not yet published on AUR):** `PKGBUILD` builds from main by default. To test this development branch, set `_branch=feat/v1.3-performance` in a local copy of the recipe, then run `makepkg -si` as a normal user. Start using `tux-desktop-pet`; use `tux-desktop-pet --demo` or `tux-desktop-pet --check` for tests. For toy keybindings use `tux-desktop-pet --toy ball` and `tux-desktop-pet --toy fish`. Package files live in `/usr/share/tux-desktop-pet`. User overrides live in `${XDG_CONFIG_HOME:-$HOME/.config}/tux-desktop-pet/`; the packaged launcher imports legacy local settings on first run without overwriting existing files.

Malformed user configuration is ignored with a diagnostic; defaults remain available. The reaction queue holds at most eight pending events.

## v1.4 Life (development branch)

Optional music detection uses MPRIS through `playerctl`. While playback is reported as Playing, Tux can dance during seconds 0–9 of each of the first four minutes of a five-minute cycle, with the fifth minute reserved for rest. The cycle does not restart on pause; game reactions, toys, physics and petting take priority. This is a 48-frame timed dance loop with shoulder sway, flipper movement and alternating foot taps, not audio beat analysis.

Middle-click Tux to open the settings menu. Settings and mood are stored locally in `${XDG_CONFIG_HOME:-$HOME/.config}/tux-desktop-pet/`. A low laptop battery encourages sleep; charging wakes a sleeping pet. Cursor reactions depend on mood. Clothing uses fitted, licensed PNG layers. Phone, book and laptop props were removed; food reminders have been removed. Weather uses a small indicator. Sounds are off by default and optionally use the desktop sound theme via `canberra-gtk-play`. Performance mode slows optional polling and disables optional dance effects; it does not disable game OCR or change physics.

Terminal reactions are explicit: no shell history is read. Example Bash/Zsh wrapper (replace the path for a package installation):
```bash
tuxrun() {
  local rc=0
  "$@" || rc=$?
  python3 "$HOME/.local/share/tux-desktop-pet/life.py" terminal "$rc"
  return "$rc"
}
# tuxrun make
```
The terminal helper sends only the exit status category, locally. The optional companion follows on the floor and can be petted; it does not yet share the full physics or toy state machine. Optional monitor following transfers Tux to the display under the cursor only in a passive state, rather than walking seamlessly across screens. Dedicated activity sprite sheets are not yet implemented.

### Wardrobe and desktop life
Middle-click the pet or add this line to your Hyprland configuration (adjust the path if needed):
```ini
bind = SUPER ALT, A, exec, bash ~/.local/share/tux-desktop-pet/start.sh --wardrobe
```
For the Arch package: `bind = SUPER ALT, A, exec, tux-desktop-pet --wardrobe`.
Select from seven accessories or None, toggle a companion and monitor following, and change behaviour. Clothing uses synchronized transparent layers fitted individually to idle, walk, run, jump, fall, fly, carrying, chewing, stretching, work and dance frames. Each layer follows the same mirroring and transforms as the pet. Deep sleep, climbing, tumbling/sliding and large win/loss sheets use the original undressed sprites until individually fitted.

Weather remains offline by default. To explicitly enable automatic weather, supply your own coordinates to `python3 life.py set weather_lat LATITUDE` and `python3 life.py set weather_lon LONGITUDE`, then `python3 life.py set weather auto`. Only those coordinates go to Open-Meteo, with results cached for 30 minutes. There is no automatic location lookup. Select None to stop requests.

### Work together
With a recognized terminal or code editor focused, Tux types on his own laptop for up to 30 seconds in each three-minute cycle. This is a 36-frame loop with alternating flippers, based on the original sprite. The focus check uses application class only; it does not record keystrokes, commands or titles. Game reactions, toys and dragging take priority. Disable Work together in Behaviour or enable Performance mode to turn it off. Focus is a proxy for working, not a measurement of actual keyboard use.

### Security, privacy and first launch
See [security policy](SECURITY.md), [privacy notice](PRIVACY.md) and [artwork provenance](ASSET_CREDITS.md). On first opening the wardrobe a three-step guide appears; Skip or Get started dismisses it permanently. Reopen it using Quick guide. Mix one item per slot: headwear (hat, cap, crown), face (glasses), neck (scarf, bow tie), and audio (headphones). A new item replaces only its own slot; click an equipped item again to remove it. Clear outfit removes all four slots. Older single-item settings migrate automatically. Behaviour includes a switch for automatic OCR.
For preview builds with an attestation, verify the ZIP with:
```sh
gh attestation verify tux-desktop-pet.zip --repo trinadcatyi/tux-desktop-pet
```
Use the GitHub Releases page for update checks. No background updater is included. For real-session CPU and memory measurements, run `python3 tools/benchmark.py PID --seconds 30` from the source checkout, replacing PID with the pet's Quickshell process ID. Repeat with OCR enabled/disabled, idle and during a game. Results are environment-dependent; no live benchmark is claimed.

### Control panel
The native Qt Quick panel has a fitting room with live idle, walking, dance and work previews; slot-based inventory; grouped behaviour and privacy switches; display controls; and Graphite, Paper and OLED themes. The guided setup is available from the help button. Theme and outfit are saved locally. The panel is loaded only while open. CI renders the real panel offscreen using Qt and a mock shell controller; this is not a live Wayland integration test.

### Fitted attachments
Each supported original pose has independent head, eye and neck landmarks. Walking/running/jumping/falling/flying use calibrated eye coordinates; derived poses use head-cap tracking. Side-view glasses use a narrow far lens and a temple arm; the pupils stay visible. Hats pivot on their contact edge, neckwear is clipped to the visible body and excludes the beak. Dance layers use the same deformation as the original sprite. The build checks every generated layer and provides contact sheets and GIFs. Deep sleep, climbing, sliding and large reaction sheets still use the undressed source frames.

### Motion branch
Physics runs at a fixed 60 Hz independently of the timer cadence, with bounded catch-up and suspension protection. Walking and running select original frames from actual travelled distance; jump, fall and flight use the classic pre-Motion frame sequence and air integration. Window contact is consistent with the 112 px source-foot baseline. No new interpolated or morphed frames. Original toy, reaction, rage and wardrobe logic is preserved. Live Hyprland validation and the exact historical v38 code comparison remain separate.

When outputs temporarily disappear, physics pauses and Tux recovers to a visible position on return. Normal idle sleep remains, and nearby pointer movement wakes him. Qt tests simulate output loss; live Hyprland DPMS is not covered.

Short left click pets Tux; hold and move at least 6 logical pixels to drag. Middle click opens the wardrobe. Snowball projectiles and FEED ME prompts are removed. For a temporary Hyprland wardrobe binding, run `hyprctl keyword bind 'SUPER ALT, A, exec, bash ~/.local/share/tux-desktop-pet/start.sh --wardrobe'` if the combination is free. Add the documented binding to your configuration for persistence.
