<p align="center"><img src="docs/media/tux.png" alt="Tux" width="112"></p>

# Tux Desktop Pet · v1.3.1

**Your desktop. His playground.**

An interactive Linux penguin that climbs, plays, dresses up and laughs when you lose.

[English](README.md) · [Русский](README.ru.md) · [Releases](https://github.com/trinadcatyi/tux-desktop-pet/releases) · [Issues](https://github.com/trinadcatyi/tux-desktop-pet/issues)

![GitHub release](https://img.shields.io/github/v/release/trinadcatyi/tux-desktop-pet) ![License](https://img.shields.io/github/license/trinadcatyi/tux-desktop-pet) ![Platform](https://img.shields.io/badge/platform-Hyprland%20%2F%20Wayland-1698a5)

[Download v1.3.1](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1) · [Changelog](CHANGELOG.md)

[![VirusTotal — 0 detections reported](https://img.shields.io/badge/VirusTotal-0%20detections-brightgreen)](https://www.virustotal.com/gui/file/ff633f5a4873176f53de7f400a9350030527105459ba2d4b479dca286b797a7c?nocache=1)

0/64 detections for the full v1.3.1 ZIP (SHA-256 in the report).

![Animation sampler from the packaged sprites](docs/media/demo.gif)

*Offline animation sampler from the actual packaged sprites and accessory atlases; not a recording of the live desktop.*

## Meet Tux

- Walks, runs, climbs and jumps on your desktop; sleeps, tumbles, laughs and shoots lasers.
- Fetches a ball, catches a fish, responds to the cursor and petting. Reacts to supported game result banners with local OCR.
- Types on a laptop with Work Together and dances while music is playing. Optional battery, terminal and companion reactions.
- Black Liquid Glass, OLED and Paper themes, with three effect levels, five accent colours and a searchable wardrobe.
- 40 accessories in four independent slots (18 head, 8 face, 9 neck, 5 audio), with up to 12 saved outfits and animation previews.

![All 40 items rendered on the packaged Tux sprite](docs/media/wardrobe.png)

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

## Requirements

Hyprland, Quickshell, Python 3, Bash, grim and Tesseract. [Arch and Nix dependencies](docs/INSTALLATION.md).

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

For custom paths, upgrades and source snapshots, see [installation](docs/INSTALLATION.md).

## Controls

| Input | Action |
|---|---|
| Left click / right click Tux | Pet Tux |
| Left drag and release Tux | Move or throw him |
| Super + Alt + A | Wardrobe & Settings |
| Super + Alt + B | Spawn ball at cursor |
| Super + Alt + F | Spawn fish at cursor |
| Left drag and release toy | Throw the toy |

Delete while hovering over a loose ball (live Hyprland key routing not yet verified). [Configure shortcuts](docs/CONFIGURATION.md).

**Uninstall** (stop Tux first):
```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash ~/.local/share/tux-desktop-pet/uninstall.sh
```

## Privacy

Game OCR runs locally. No telemetry. Settings stay on your device. [Details](PRIVACY.md).

## Documentation

[Installation](docs/INSTALLATION.md) · [Configuration](docs/CONFIGURATION.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Development](docs/DEVELOPMENT.md) · [Performance](docs/PERFORMANCE.md) · [History](docs/history/README.md)

Code: [MIT](LICENSE) · [Artwork](ASSET_CREDITS.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md).
