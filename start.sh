#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
action=${1:-play}
usage(){ echo 'Usage: bash start.sh [--demo | --check | --wardrobe | --wardrobe-debug | --toy ball|fish | --terminal STATUS | --status | --stop | --restart | --version]' >&2; }
case "$action" in
 --version) echo 'Tux Desktop Pet 1.3.1 — Bug Fix & Stability Update (candidate)';exit 0;;
 --toy) [[ $# == 2 && ( "$2" == ball || "$2" == fish ) ]] || { usage;exit 2; };;
 --terminal) [[ $# == 2 && "$2" =~ ^[0-9]+$ ]] || { usage;exit 2; };;
 play|--demo|--check|--wardrobe|--wardrobe-debug|--status|--stop|--restart) [[ $# -le 1 ]] || { usage;exit 2; };;
 *) usage;exit 2;;
esac
qsbin=$(command -v qs || command -v quickshell || true)
tools=(python3)
case "$action" in
 play|--restart|--check) tools+=(grim hyprctl tesseract);;
 --toy) tools+=(hyprctl);;
esac
missing=()
for tool in "${tools[@]}";do command -v "$tool" >/dev/null || missing+=("$tool");done
case "$action" in
 play|--restart|--demo|--wardrobe-debug|--status|--stop) [[ -n "$qsbin" ]] || missing+=(quickshell);;
esac
need_rus=0
case "$action" in
 play|--restart|--check)
 if [[ -z "${TUX_TESSDATA_DIR:-}" ]] && command -v tesseract >/dev/null;then
   installed_languages=$(tesseract --list-langs 2>/dev/null || true)
   if ! grep -qx rus <<< "$installed_languages";then need_rus=1;fi
 fi;;
esac
if [[ -z "${TUX_IN_SHELL:-}" ]] && command -v nix-shell >/dev/null && (( ${#missing[@]} > 0 || need_rus )); then
    export TUX_IN_SHELL=1 TUX_ACTION="$action" TUX_ARG="${2:-}"
    exec nix-shell ./shell.nix --run 'if [ -n "$TUX_ARG" ]; then exec bash ./start.sh "$TUX_ACTION" "$TUX_ARG"; else exec bash ./start.sh "$TUX_ACTION"; fi'
fi
if (( ${#missing[@]} ));then printf 'Missing dependencies / Не хватает зависимостей: %s\n' "${missing[*]}" >&2;exit 1;fi
case "$action" in
 --wardrobe) if [[ -n "$qsbin" ]] && "$qsbin" ipc -p "$PWD/shell.qml" call tux wardrobe >/dev/null 2>&1;then exit 0;fi;exec python3 life.py wardrobe;;
 --toy) exec python3 toy.py "$2";;
 --terminal) exec python3 life.py terminal "$2";;
 --check) exec python3 gamewatch.py --check;;
 --status) exec "$qsbin" list -p "$PWD/shell.qml";;
 --stop) exec "$qsbin" kill -p "$PWD/shell.qml";;
 --restart) "$qsbin" kill -p "$PWD/shell.qml" || true;;
 --wardrobe-debug) exec "$qsbin" -n -p "$PWD/WardrobeDebug.qml";;
 --demo) export TUX_DEMO=1;;
esac
# One instance for this exact config path; other desktop shells are untouched.
python3 life.py bind-wardrobe "$PWD/start.sh"
exec "$qsbin" -n -p "$PWD/shell.qml"
