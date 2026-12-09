<h1 align="center"><img src="docs/media/banner.svg" alt="Tux Desktop Pet — Your desktop. His playground." width="800"></h1>
<p align="center">An interactive Linux penguin that climbs, plays, dresses up and laughs when you lose.</p>
<p align="center">
  <a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/latest"><img src="https://img.shields.io/github/v/release/trinadcatyi/tux-desktop-pet?style=flat-square&amp;color=576d83" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-576d83?style=flat-square" alt="MIT code license"></a>
  <a href="docs/INSTALLATION.md"><img src="https://img.shields.io/badge/Hyprland-Wayland-576d83?style=flat-square" alt="Hyprland / Wayland"></a>
  <a href="https://github.com/trinadcatyi/tux-desktop-pet/actions/workflows/post-release-audit.yml?query=branch%3Acleanup%2Frepository-polish"><img src="https://img.shields.io/github/actions/workflow/status/trinadcatyi/tux-desktop-pet/post-release-audit.yml?branch=cleanup%2Frepository-polish&amp;style=flat-square" alt="Regression CI"></a>
  <a href="https://www.virustotal.com/gui/file/8d523b026b0c3394d0dc195f807f5674a2a3e17e89278c19d30a1965aede81b0"><img src="https://img.shields.io/badge/VirusTotal-v1.3.5%20%7C%200%20detections-brightgreen?style=flat-square" alt="VirusTotal v1.3.5: 0 detections"></a>
</p>
<p align="center"><sub>VirusTotal: 0 detections reported by the author for the public v1.3.5 ZIP. <a href="https://www.virustotal.com/gui/file/8d523b026b0c3394d0dc195f807f5674a2a3e17e89278c19d30a1965aede81b0">Scan report</a> · SHA-256: <code>8d523b026b0c3394d0dc195f807f5674a2a3e17e89278c19d30a1965aede81b0</code></sub></p>
<p align="center">
  <strong><a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.5/tux-desktop-pet-v1.3.5.zip">Download v1.3.5 ↓</a></strong>
  &nbsp;·&nbsp; <a href="https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.5">Release assets</a>
  &nbsp;·&nbsp; <a href="README.md">English</a>
  &nbsp;·&nbsp; <a href="README.ru.md">Русский</a>
</p>
<p align="center">
  <img src="docs/media/demo.gif" alt="Tux animation demo" width="448">
</p>
<p align="center"><sub>Demo composed from packaged sprites and atlases, not a desktop recording.</sub></p>

## Meet Tux

- **Desktop companion.** Walks, runs, climbs windows, sleeps and reacts to the cursor and petting.
- **Playful physics.** Toss Tux, throw a ball, offer a fish or watch him fire lasers.
- **Game reactions.** Celebrates victories and laughs at defeats when supported game banners are recognized.
- **Music & Work Together.** Dances to music and works at a laptop alongside you.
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

## What's new in v1.3.5 — Window Fix

Fixed invisible platforms, floating wet edges and snow on windows hidden behind fullscreen or maximized applications. All Weather Update effects are retained.

Choose **Off, Snow, Rain or Sun** in Tux Studio → Appearance.

- **Snow:** drifting flakes, fluffy snow on the floor and eligible window tops, gradual melting.
- **Rain:** angled drops, wet window edges, shallow puddles, expanding ripples and upward splashes.
- **Sun:** warm halo, slowly rotating rays and a sandy floor.
- **Instant Menu:** asynchronously preloaded wardrobe, immediate hide on close and independent shortcut-event handling.
- **Graphics:** Performance, Balanced and Ultra adjust particle density. Weather is local, with no weather API or location access.
- The 40 public accessories, smaller caps and original movement remain intact.

## Install

Requires Hyprland / Wayland, Quickshell, Bash, Python 3, grim and Tesseract. See [installation requirements](docs/INSTALLATION.md) for Arch Linux and NixOS.

Paste the entire command into your terminal (Bash, Zsh or Fish). It downloads the full release ZIP and checks its SHA-256 before installing. Requires curl and sha256sum; stop any running Tux instance before upgrading.

```bash
bash -ec '
base="https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.3.5"
work="$(mktemp -d)"
cd "$work"
curl -fL --retry 3 -O "$base/tux-desktop-pet-v1.3.5.zip"
curl -fL --retry 3 -O "$base/SHA256SUMS-full.txt"
sha256sum -c SHA256SUMS-full.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.5.zip extracted
cd extracted/tux-desktop-pet
bash install.sh
bash "$HOME/.local/share/tux-desktop-pet/start.sh" --version
bash "$HOME/.local/share/tux-desktop-pet/start.sh"
'
```

After downloading, installation runs without sudo and does not require network access if dependencies are available. Use the full release ZIP rather than GitHub's automatic source ZIP. Existing outfits, settings and dictionaries are retained. This installs to the default location; use a custom destination to preserve a separate installation.

<details>
<summary>Historical v1.3 → v1.3.1 patch</summary>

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

[Changelog](CHANGELOG.md) · [Releases](https://github.com/trinadcatyi/tux-desktop-pet/releases/tag/v1.3.5) · [History](docs/history/README.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Source code: [MIT](LICENSE). Artwork: [credits and licensing](ASSET_CREDITS.md).
