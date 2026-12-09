#!/usr/bin/env bash
# Remove only installed Tux files. User settings are kept.
set -euo pipefail
python3 - "${1:-$HOME/.local/share/tux-desktop-pet}" <<'PY'
from pathlib import Path
import json,sys
root=Path(sys.argv[1]).expanduser().absolute()
if root.is_symlink() or not (root/'.tux-install-manifest.json').is_file():
    sys.exit('Not a recognized Tux installation. No files removed.')
root=root.resolve()
manifest=root/'.tux-install-manifest.json'
if manifest.is_symlink():sys.exit('Invalid install manifest')
items=json.loads(manifest.read_text())
if not isinstance(items,list):sys.exit('Invalid install manifest')
# Validate the complete list before removing anything.
paths=[]
for name in items:
    if not isinstance(name,str):sys.exit('Invalid install manifest entry')
    p=Path(name)
    if p.is_absolute() or '..' in p.parts or len(p.parts)>2 or not p.parts:sys.exit('Invalid install manifest path')
    if len(p.parts)==2 and p.parts[0] not in ('frames','art'):sys.exit('Invalid install subdirectory')
    target=root/p
    if target.parent.is_symlink() or target.is_dir():sys.exit('Unexpected install path; no files removed')
    # Keep editable dictionaries and their backups.
    if p.name in ('games.json','outcomes.txt','games.json.dist','outcomes.txt.dist'):continue
    paths.append(target)
for p in paths:p.unlink(missing_ok=True)
manifest.unlink()
for sub in ('frames','art'):
    try:(root/sub).rmdir()
    except OSError:pass
print('Removed installed Tux files. User settings and dictionaries retained.')
print('Close the running pet before uninstalling. Existing Hyprland bindings are not modified.')
PY
