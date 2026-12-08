#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
action=${1:-play}
if [[ "$action" == --wardrobe ]]; then exec python3 life.py wardrobe; fi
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
# Re-register on each normal pet startup, including Hyprland autostart.
if [[ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] && command -v hyprctl >/dev/null; then
    python3 - "$PWD/start.sh" <<'PY'
import json, shlex, subprocess, sys
try:
    binds=json.loads(subprocess.check_output(['hyprctl','-j','binds'],text=True,timeout=4))
    matches=[b for b in binds if b.get('modmask')==72 and str(b.get('key','')).upper()=='A' and b.get('submap','') in ('','default')]
    if not matches:
        result=subprocess.run(['hyprctl','keyword','bind','SUPER ALT, A, exec, bash '+shlex.quote(sys.argv[1])+' --wardrobe'],capture_output=True,text=True,timeout=4)
        if result.returncode==0 and result.stdout.strip()=='ok': print('Win + Alt + A: enabled')
        else: print('Win + Alt + A: registration failed; middle-click works',file=sys.stderr)
    elif not any(b.get('dispatcher')=='exec' and '--wardrobe' in str(b.get('arg','')) and 'tux-desktop-pet' in str(b.get('arg','')) for b in matches):
        print('Win + Alt + A: occupied; existing binding preserved',file=sys.stderr)
except (OSError,ValueError,subprocess.SubprocessError):
    pass
PY
fi
exec qs -n -p "$PWD/shell.qml"
