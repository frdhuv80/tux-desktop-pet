# Tux Desktop Pet v1.3.1 — Bug Fix & Stability Update

Stable code-only update for v1.3. No graphic assets are redistributed. This is not a standalone installer.

Place your previously obtained local `tux-desktop-pet-v1.3.zip`, the new `tux-desktop-pet-v1.3.1-patch.zip` and its `SHA256SUMS.txt` in one directory. Run:

```bash
sha256sum -c SHA256SUMS.txt
python3 -m zipfile -e tux-desktop-pet-v1.3.1-patch.zip tux-1.3.1-patch
bash ~/.local/share/tux-desktop-pet/start.sh --stop
bash tux-1.3.1-patch/update.sh "$PWD/tux-desktop-pet-v1.3.zip"
bash ~/.local/share/tux-desktop-pet/start.sh --version
bash ~/.local/share/tux-desktop-pet/start.sh
```

Skip --stop if Tux is already stopped. For a custom installation directory, provide it as the second argument to update.sh and adjust the launcher paths. The updater checks the exact baseline SHA-256, overlays only the reviewed text files into a temporary directory and invokes the original installer. Preferences, outfits and custom dictionaries are preserved. No new graphics are downloaded. Use a lawfully obtained local v1.3 archive.

The automatic source archives for this tag also exclude graphic assets and are not standalone builds. [Full v1.3 documentation](https://github.com/trinadcatyi/tux-desktop-pet/blob/46845d5d3eaa66d84927c5c5ccbc8223200b4863/README.md). [Русский](README.ru.md) · [Changelog](CHANGELOG.md) · [Asset credits](ASSET_CREDITS.md) · [Regression CI](https://github.com/trinadcatyi/tux-desktop-pet/actions/runs/48238019816).
