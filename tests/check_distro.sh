#!/usr/bin/env bash
# Real packages and installed launcher, no compositor or mocked executables.
set -euo pipefail
cd /src
baseline=${1:?baseline ZIP required}
distro=${2:?distro required}
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export HOME="$work/home" XDG_CONFIG_HOME="$work/config" XDG_RUNTIME_DIR="$work/runtime" XDG_CACHE_HOME="$work/cache" XDG_DATA_HOME="$work/data"
unset HYPRLAND_INSTANCE_SIGNATURE WAYLAND_DISPLAY DISPLAY
install -d -m 700 "$HOME" "$XDG_CONFIG_HOME" "$XDG_RUNTIME_DIR" "$XDG_CACHE_HOME" "$XDG_DATA_HOME"
test "$(stat -c %a "$XDG_RUNTIME_DIR")" = 700
qsbin=$(command -v qs || command -v quickshell)
command -v python3
command -v grim
command -v tesseract
command -v playerctl
if [[ "$distro" = arch ]]; then
    command -v hyprctl
    pacman -Q quickshell qt6-base qt6-declarative hyprland
fi
QT_QPA_PLATFORM=offscreen "$qsbin" --version
if [[ -n "${TUX_TESSDATA_DIR:-}" ]]; then
    langs=$(tesseract --tessdata-dir "$TUX_TESSDATA_DIR" --list-langs)
else
    langs=$(tesseract --list-langs)
fi
printf '%s\n' "$langs"
grep -qx eng <<< "$langs"
grep -qx rus <<< "$langs"
expected=$(bash ./start.sh --version)
[[ "$expected" =~ ^Tux\ Desktop\ Pet\ [0-9]+(\.[0-9]+)+ ]]
dest="$work/Tux install"
bash ./install.sh "$dest"
test -x "$dest/start.sh" && test -x "$dest/install.sh" && test -x "$dest/uninstall.sh"
actual=$("$dest/start.sh" --version)
printf 'Source version: %s\nInstalled version: %s\n' "$expected" "$actual"
[[ "$actual" = "$expected" ]]
if "$dest/start.sh" --toy bad; then
    echo 'Invalid command unexpectedly succeeded' >&2
    exit 1
else
    test "$?" = 2
fi
bash "$dest/uninstall.sh" "$dest"
test ! -e "$dest/start.sh"
test ! -e "$dest/.tux-install-manifest.json"
test -f "$dest/outcomes.txt"
python3 tests/test_install_update.py "$baseline"
echo "PASS $distro real dependencies, headless install/version, exit codes, upgrade, reinstall and uninstall"
