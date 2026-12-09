<p align="center"><img src="docs/media/tux.png" alt="Tux" width="112"></p>

# Tux Desktop Pet · v1.3.1

**Bug Fix & Stability Update** — a little Linux penguin with a wardrobe, playful physics and a personality of its own.

[English](README.md) · [Русский](README.ru.md) · [Releases](https://github.com/trinadcatyi/tux-desktop-pet/releases) · [Issues](https://github.com/trinadcatyi/tux-desktop-pet/issues)

![GitHub release](https://img.shields.io/github/v/release/trinadcatyi/tux-desktop-pet) ![License](https://img.shields.io/github/license/trinadcatyi/tux-desktop-pet) ![Platform](https://img.shields.io/badge/platform-Hyprland%20%2F%20Wayland-1698a5)

[Download v1.3.1](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1) · [Changelog](CHANGELOG.md)

[![VirusTotal — 0 detections reported](https://img.shields.io/badge/VirusTotal-0%20detections-brightgreen)](https://www.virustotal.com/gui/file/ff633f5a4873176f53de7f400a9350030527105459ba2d4b479dca286b797a7c?nocache=1)

![Animation sampler from the packaged sprites](docs/media/demo.gif)

*Offline animation sampler from the actual packaged sprites and accessory atlases; not a recording of the live desktop.*

## Meet Tux

- Walks, runs, climbs and jumps on your desktop; sleeps, tumbles, laughs and shoots lasers.
- Fetches a ball, catches a fish, responds to the cursor and petting. Reacts to supported game result banners with local OCR.
- Types on a laptop with Work Together and dances while music is playing. Optional battery, terminal and companion reactions.
- Black Liquid Glass, OLED and Paper themes, with three effect levels, five accent colours and a searchable wardrobe.
- 40 accessories in four independent slots (18 head, 8 face, 9 neck, 5 audio), with up to 12 saved outfits and animation previews.

![All 40 items rendered on the packaged Tux sprite](docs/media/wardrobe.png)

The media previews above are included in the source/download package; the installed runtime does not copy them.

## Requirements

A Hyprland Wayland session; Bash, Python 3, Quickshell (`qs` or `quickshell`), `hyprctl`, `grim`, and Tesseract with English/Russian dictionaries for the default OCR configuration. Optional: `playerctl` for music, `canberra-gtk-play` for sound, Git for source checkout. Qt/QML modules are supplied by the Quickshell installation; the panel uses Qt Quick and Qt Quick Controls. Other compositors are not supported by the current implementation.

**Arch Linux:** install the required tools from your configured repositories. Package availability varies; see the [Arch package search](https://archlinux.org/packages/) for Quickshell and Tesseract. The project itself is not published on AUR. Typical package names: `python`, `quickshell`, `grim`, `tesseract`, `tesseract-data-eng`, `tesseract-data-rus`, `playerctl`. Dependency installation and app install/uninstall passed in an Arch container.

**NixOS:** the included `shell.nix` provides Python, Quickshell, grim, Tesseract dictionaries and playerctl through `nix-shell` when the launcher detects missing dependencies. Run within Hyprland. Dependency setup and app install/uninstall passed in a Nix container.

## Install and run

Download `tux-desktop-pet-v1.3.1.zip` and `SHA256SUMS-full.txt` from the release assets. In the download directory:

```bash
sha256sum -c SHA256SUMS-full.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1.zip tux-extracted
cd tux-extracted/tux-desktop-pet
bash install.sh
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

The full package installs offline to `~/.local/share/tux-desktop-pet/` without sudo. To use a different directory, pass it to `install.sh`; adjust all launcher paths accordingly. The installer validates both sprite and wardrobe manifests before writing.

**Small patch for existing v1.3 users:** download `tux-desktop-pet-v1.3.1-patch.zip` and `SHA256SUMS.txt` from the same release. Keep your existing local v1.3 ZIP. Stop Tux first (skip the first command if already stopped).

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1-patch.zip tux-1.3.1-patch
bash tux-1.3.1-patch/update.sh "$PWD/tux-desktop-pet-v1.3.zip"
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

For a fresh installation, use the full ZIP above, not the automatic GitHub Source code ZIP: the existing tag is preserved as the original patch-source snapshot. For an upgrade with the full ZIP, stop Tux first. Settings and custom dictionaries are retained.

## Controls

| Input | Action |
|---|---|
| Left click / right click Tux | Pet Tux |
| Left drag and release Tux | Move or throw him |
| Super + Alt + A | Wardrobe & Settings |
| Super + Alt + B | Spawn ball at cursor |
| Super + Alt + F | Spawn fish at cursor |
| Left drag and release toy | Throw the toy |

The update implements Delete while hovering over a loose ball, subject to compositor keyboard focus (live Hyprland verification pending). The last spawned toy replaces the previous one. The launcher attempts to register A/B/F in the current session without replacing unrelated bindings. For persistent configuration, add one matching format only (remove any duplicate or outdated Tux entries first).

Hyprlang (`hyprland.conf`):

```ini
bind = SUPER ALT, A, exec, bash ~/.local/share/tux-desktop-pet/start.sh --wardrobe
bind = SUPER ALT, B, exec, bash ~/.local/share/tux-desktop-pet/start.sh --toy ball
bind = SUPER ALT, F, exec, bash ~/.local/share/tux-desktop-pet/start.sh --toy fish
exec-once = bash ~/.local/share/tux-desktop-pet/start.sh
```

Lua (Hyprland versions supporting Lua configuration):

```lua
hl.bind("SUPER + ALT + A", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --wardrobe"))
hl.bind("SUPER + ALT + B", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --toy ball"))
hl.bind("SUPER + ALT + F", hl.dsp.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh --toy fish"))
hl.on("hyprland.start", function()
  hl.exec_cmd("bash ~/.local/share/tux-desktop-pet/start.sh")
end)
```

Use only one autostart entry. Reload your Hyprland configuration after editing bindings.

## Wardrobe & settings

Open **Tux Studio** with `Super + Alt + A`. Four tabs keep the wardrobe and preferences in one place.

### Wardrobe

<p align="center"><img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/04-wardrobe.png" alt="Tux Studio wardrobe preview" width="760"></p>

- **40 accessories:** 18 headwear, 8 eyewear, 9 neckwear and 5 audio items.
- Combine one item from each of the four slots. Equipping another item replaces only its own slot; click an equipped item again to remove it.
- Search and filter the inventory, try outfits in the animated fitting room, and save up to 12 named looks.
- Preview movement, climbing, sleeping and other animations without leaving the panel.

### Settings

| Tab | Controls |
|---|---|
| **Behaviour** | Music, laptop work, cursor interaction, second penguin, game recognition, terminal and battery reactions, sounds, performance mode. |
| **Displays** | Current monitor and optional following across displays while idle. |
| **Appearance** | Three themes, three effect levels and five accent colours. |

| Black Liquid Glass | OLED | Paper |
| :---: | :---: | :---: |
| <img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-dark.png" alt="Black Glass preview" width="270"> | <img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-oled.png" alt="OLED preview" width="270"> | <img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-light.png" alt="Paper preview" width="270"> |
| Translucent dark surface | Opaque true black | Warm light surface |

Choose **Performance**, **Balanced** or **Ultra Glass** effects and a gold, ice, mint, rose or violet accent. Ultra Glass effects apply to the Black Glass theme.

*Panel previews are from the release assets, not a live Hyprland recording.*

Outfits and preferences are saved locally in `${XDG_CONFIG_HOME:-$HOME/.config}/tux-desktop-pet/life.json`.

## OCR & terminal reactions

Automatic OCR is limited to supported focused game windows; screenshots are processed locally with grim and Tesseract. Configure installed `games.json` to add game classes and optional regions (relative `[x,y,width,height]` fractions):

```json
{"languages":["eng","rus"],"game_window_classes":["my-game"],"game_regions":{"my-game":[0.1,0.1,0.8,0.5]}}
```

Use `hyprctl -j clients` to obtain the exact window class. Add one actual game banner per line under `[win]` or `[loss]` in installed `outcomes.txt`. Restart after editing. Select installed languages with `TUX_OCR_LANGS=eng+rus` if needed. Do not put ambiguous team-result messages into the dictionary without context. Disable OCR in Behaviour to stop automatic screen recognition.

Terminal reactions are explicit, not shell-history monitoring. For example:

```bash
tuxrun() {
  local rc=0
  "$@" || rc=$?
  bash "$HOME/.local/share/tux-desktop-pet/start.sh" --terminal "$rc"
  return "$rc"
}
```

## Maintenance

All the following are supported launcher arguments:

| Option | Purpose |
|---|---|
| `--version` | Print version |
| `--status` | List Quickshell instance for this config |
| `--stop` | Stop this config |
| `--restart` | Restart this config |
| `--demo` | Demonstrate game reactions |
| `--check` | Diagnose screen capture and OCR |
| `--wardrobe` | Toggle wardrobe |
| `--wardrobe-debug` | Open separate frame/attachment inspector |
| `--toy ball` / `--toy fish` | Spawn toy |
| `--terminal STATUS` | Send explicit exit status |

Pass these to `bash ~/.local/share/tux-desktop-pet/start.sh`.

**Update:** stop the old pet, extract the matching new ZIP into a fresh directory, and rerun its installer. Existing dictionaries, preferences and outfits are preserved; new dictionary defaults are stored as `.dist` files. For a complete source checkout, fetch tags and switch to the desired verified release before reinstalling. Do not mix asset files from different versions.

**Uninstall:**

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash ~/.local/share/tux-desktop-pet/uninstall.sh
```

The uninstaller removes tracked installation files, keeping settings and dictionaries. Remove any manually added Hyprland bindings/autostart separately. Back up settings before manually deleting the config directory.

## Troubleshooting

- Missing dependencies: run `command -v qs quickshell python3 grim hyprctl tesseract`; either Quickshell executable name is sufficient. Run `tesseract --list-langs` and ensure the selected dictionaries exist.
- Old version: run `start.sh --version` at the installed path, stop old instances, install from a fresh extraction and avoid duplicate autostarts.
- Missing reactions: run `start.sh --check` from the active Hyprland session. This diagnostic can capture whole monitors; “no event” is normal without a result banner. `grim /tmp/tux-check.png` can help isolate capture errors; remove the diagnostic image afterwards.
- Shortcut conflict: use `hyprctl -j binds` and check A/B/F. The launcher deliberately preserves unrelated shortcuts.
- Incorrect clothing: use `--wardrobe-debug` and record the item, animation, frame and direction.
- Report your distro, Quickshell/Hyprland versions, monitor layout and reproducible steps in Issues. Redact private data.

## Privacy, licensing & status

OCR uses local subprocesses; no telemetry implementation was found in the reviewed runtime source. The installer may fetch verified legacy frames if missing. See [Privacy](PRIVACY.md) and [Security](SECURITY.md).

Project code: [MIT](LICENSE). Legacy Fluent artwork has separate MIT attribution; the rights associated with the original artwork's visual reference have not been independently verified. See [Asset credits](ASSET_CREDITS.md). The original frames were generated with ChatGPT specifically for this project, using an image from Reddit as a visual reference. The reference image's license has not been independently verified.

Live Hyprland/Quickshell and GPU/FPS were not independently reproduced; Arch and Nix container installation passed. See [Changelog](CHANGELOG.md) and [Contributing](CONTRIBUTING.md).
