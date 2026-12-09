<p align="center">
  <img src="docs/media/tux.png" width="112" alt="Tux">
</p>
<h1 align="center">Tux Desktop Pet</h1>
<p align="center"><strong>Your desktop. His playground.</strong></p>
<p align="center">An interactive Linux penguin that climbs, plays, dresses up and laughs when you lose.</p>
<p align="center">
  <a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1"><img src="https://img.shields.io/github/v/release/trinadcatyi/tux-desktop-pet?style=flat-square&amp;color=576d83" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-576d83?style=flat-square" alt="MIT code license"></a>
  <a href="docs/INSTALLATION.md"><img src="https://img.shields.io/badge/Hyprland-Wayland-576d83?style=flat-square" alt="Hyprland / Wayland"></a>
  <a href="https://github.com/trinadcatyi/tux-desktop-pet/actions/workflows/post-release-audit.yml?query=branch%3Acleanup%2Frepository-polish"><img src="https://img.shields.io/github/actions/workflow/status/trinadcatyi/tux-desktop-pet/post-release-audit.yml?branch=cleanup%2Frepository-polish&amp;style=flat-square" alt="Regression CI"></a>
  <a href="https://www.virustotal.com/gui/file/ff633f5a4873176f53de7f400a9350030527105459ba2d4b479dca286b797a7c"><img src="https://img.shields.io/badge/VirusTotal-0%2F64-brightgreen?style=flat-square" alt="VirusTotal 0/64"></a>
</p>
<p align="center"><sub>VirusTotal: 0/64 for the full v1.3.1 ZIP only (SHA-256 in the report).</sub></p>
<p align="center">
  <strong><a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/tux-desktop-pet-v1.3.1.zip">Download v1.3.1 ↓</a></strong>
  &nbsp;·&nbsp; <a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1">Release assets</a>
  &nbsp;·&nbsp; <a href="README.md">English</a>
  &nbsp;·&nbsp; <a href="README.ru.md">Русский</a>
</p>
<p align="center">
  <img src="docs/media/demo.gif" alt="Tux animation demo" width="420">
</p>
<p align="center"><sub>Demo composed from packaged sprites and atlases, not a desktop recording.</sub></p>

## Meet Tux

- **Desktop companion.** Walks, runs, climbs windows, sleeps and reacts to the cursor and petting. Works at a laptop and dances to music.
- **Playful physics.** Toss Tux, throw a ball, offer a fish or watch him fire lasers.
- **Game reactions.** Celebrates victories and laughs at defeats when supported game banners are recognized.
- **Make him yours.** Dress up Tux and personalize the companion, behaviour and display settings in Tux Studio.

## Tux Studio

Open the wardrobe and settings with **Super + Alt + A**.

<p align="center"><img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/04-wardrobe.png" width="720" alt="Tux Studio wardrobe"></p>

**40 accessories · 4 independent slots · 12 saved outfits · 12 animation previews**

Mix headwear, eyewear, neckwear and audio accessories. Search the collection, preview animations and save your favourite looks. Choose from three effect levels and five accent colours.

<p align="center"><img src="docs/media/wardrobe.png" width="680" alt="All 40 accessories rendered on Tux"></p>

### Three themes

<p align="center">
  <a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-dark.png"><img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-dark.png" width="220" alt="Black Liquid Glass"></a>
  <a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-oled.png"><img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-oled.png" width="220" alt="OLED"></a>
  <a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-light.png"><img src="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3/theme-light.png" width="220" alt="Paper"></a>
</p>
<p align="center"><strong>Black Liquid Glass · OLED · Paper</strong></p>
<p align="center"><sub>Translucent dark, true black and warm light. Tap a preview to enlarge. Rendered panel previews, not a live Hyprland recording.</sub></p>

## Install

Requires Hyprland / Wayland, Quickshell, Bash, Python 3, grim and Tesseract. See [installation requirements](docs/INSTALLATION.md) for Arch Linux and NixOS.

Download the [full ZIP](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/tux-desktop-pet-v1.3.1.zip) and [SHA256SUMS-full.txt](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/SHA256SUMS-full.txt) into the same folder. Open a terminal there:

```bash
sha256sum -c SHA256SUMS-full.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1.zip tux-extracted
cd tux-extracted/tux-desktop-pet
bash install.sh
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

Installs offline without sudo when dependencies are available. Use the full release ZIP rather than GitHub's automatic source ZIP. For an upgrade, stop Tux first; existing outfits, settings and dictionaries are retained.

<details>
<summary>Update from v1.3 using the small patch</summary>

Download the [patch ZIP](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/tux-desktop-pet-v1.3.1-patch.zip) and [SHA256SUMS.txt](https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.1/SHA256SUMS.txt). Keep the original local v1.3 ZIP in the same folder. Skip the stop command if Tux is already stopped.

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1-patch.zip tux-1.3.1-patch
bash tux-1.3.1-patch/update.sh "$PWD/tux-desktop-pet-v1.3.zip"
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

</details>

[Custom paths, dependencies and launcher options →](docs/INSTALLATION.md)

## Controls

| Input | Action |
| --- | --- |
| Left / right click Tux | Pet Tux |
| Drag and release Tux | Move or throw him |
| Super + Alt + A | Wardrobe & settings |
| Super + Alt + B | Spawn a ball |
| Super + Alt + F | Spawn a fish |
| Drag and release a toy | Throw it |
| Delete over a loose ball | Remove it (live key routing not yet verified) |

[Configure shortcuts and autostart →](docs/CONFIGURATION.md)

<details>
<summary>Uninstall</summary>

```bash
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash ~/.local/share/tux-desktop-pet/uninstall.sh
```

Settings and dictionaries are retained. Remove manually configured shortcuts separately.

</details>

## Local-first privacy

Game recognition uses local screen capture and Tesseract, with no telemetry or screenshot uploads. Disable automatic recognition in Behaviour. Preferences stay on your device. [Privacy policy](PRIVACY.md).

## Documentation

[Installation](docs/INSTALLATION.md) · [Configuration](docs/CONFIGURATION.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Development](docs/DEVELOPMENT.md) · [Performance](docs/PERFORMANCE.md)

[Changelog](CHANGELOG.md) · [Releases](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.1) · [History](docs/history/README.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Source code: [MIT](LICENSE). Artwork: [credits and licensing](ASSET_CREDITS.md).
