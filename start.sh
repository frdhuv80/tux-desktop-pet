#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
action=${1:-play}
if [[ "$action" == --wardrobe ]]; then
    if command -v qs >/dev/null && qs ipc -p "$PWD/shell.qml" call tux wardrobe >/dev/null 2>&1; then exit 0; fi
    exec python3 life.py wardrobe
fi
case "$action" in
  play|--demo|--check) ;;
  *) echo "Запуск / Usage: bash start.sh [--demo | --check | --wardrobe]" >&2; exit 2 ;;
esac
tools=(python3)
if [[ "$action" != --check ]]; then tools+=(qs); fi
if [[ "$action" != --demo ]]; then tools+=(grim hyprctl tesseract); fi
missing=()
for tool in "${tools[@]}"; do
  command -v "$tool" >/dev/null || missing+=("$tool")
done
need_rus=0
if [[ "$action" != --demo && -z "${TUX_TESSDATA_DIR:-}" ]] && command -v tesseract >/dev/null; then
  installed_languages=$(tesseract --list-langs 2>/dev/null || true)
  if ! grep -qx rus <<< "$installed_languages"; then need_rus=1; fi
fi
if [[ -z "${TUX_IN_SHELL:-}" ]] && command -v nix-shell >/dev/null && (( ${#missing[@]} > 0 || need_rus )); then
  export TUX_IN_SHELL=1 TUX_ACTION="$action"
  exec nix-shell ./shell.nix --run 'exec bash ./start.sh "$TUX_ACTION"'
fi
if (( ${#missing[@]} )); then
  printf 'Для запуска нужны / Missing dependencies: %s\n' "${missing[*]}" >&2
  exit 1
fi
case "$action" in
  --check) exec python3 gamewatch.py --check ;;
  --demo) export TUX_DEMO=1 ;;
esac
# Support the active Hyprland provider; the shell also repairs bindings after reload.
python3 life.py bind-wardrobe "$PWD/start.sh"
exec qs -n -p "$PWD/shell.qml"
