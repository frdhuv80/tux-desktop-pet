# 1.6.3 Fit & Runtime — test build

- Hats: measured eye line projected into head-local coordinates, independent clearance by hat design, recalculated for all 599 poses. The original character art, physics and frame timing are unchanged. Existing non-head slots retain their measured coordinates.
- Climb/sleep: every head item rebuilt, with a fixed atlas page for all 8 climb poses. QML uses the shared frame key, synchronous image loading and Qt's bounded pixmap cache instead of forcing each returning atlas page to be decoded again. No compositor FPS or GPU claim is made.
- Runtime: explicit OCR worker restart/backoff, child cleanup on SIGTERM, stderr reporting, decoded QML local paths, A/B/F key registration without overriding unrelated shortcuts, `qs`/`quickshell` executable selection, `--toy`, `--terminal`, `--status`, `--stop`, `--restart` launcher routes, Nix installation fallback. Malformed individual window records no longer invalidate the whole cursor snapshot. Old toy events are not replayed on restart.
- Existing features: snowball projectiles and FEED ME were already removed from the supplied 1.5 baseline. No new features or stable release. No body-clothing slot exists in the supplied catalog.
- Live Hyprland/Quickshell, NixOS and Arch are not available here. Offline sprite compositions and simulated external commands do not prove compositor correctness. Tesseract and shell/Python scripts are actually executed in tests. See the regression log and audit archive.

## Install
Stop the installed pet (`bash ~/.local/share/tux-desktop-pet/start.sh --stop` on 1.6.3; on earlier versions close its launching terminal or use `qs kill -p "$HOME/.local/share/tux-desktop-pet/shell.qml"`). Extract this ZIP to a fresh directory, enter `tux-desktop-pet`, run `bash install.sh`, then `bash ~/.local/share/tux-desktop-pet/start.sh --version` and `bash ~/.local/share/tux-desktop-pet/start.sh`.
