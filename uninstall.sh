#!/usr/bin/env bash
# Remove only installed Tux files. User settings are kept.
set -euo pipefail
python3 - "${1:-$HOME/.local/share/tux-desktop-pet}" <<'PY'
from pathlib import Path
import json,sys,re
root=Path(sys.argv[1]).expanduser().absolute()
if root.is_symlink() or not (root/'.tux-install-manifest.json').is_file():
    sys.exit('Not a recognized Tux installation. No files removed.')
root=root.resolve()
manifest=root/'.tux-install-manifest.json'
if manifest.is_symlink():sys.exit('Invalid install manifest')
items=json.loads(manifest.read_text())
if not isinstance(items,list):sys.exit('Invalid install manifest')
# Validate the complete list before removing anything. Reject unrelated root files.
root_files=set(["install.sh","uninstall.sh","start.sh","shell.qml","motion.js","WardrobePanel.qml","WeatherLayer.qml","weather.js","shell.nix","gamewatch.py","toy.py","life.py","outcomes.txt","games.json","SECURITY.md","PRIVACY.md","ASSET_CREDITS.md","LICENSE","frames.sha256","wardrobe_catalog.json","wardrobe_atlas.json","wardrobe.js","WardrobeOverlay.qml","wardrobe.sha256","anatomy_debug.js","WardrobeDebug.qml","CHANGELOG.md","fit_outfits.py","make_work.py","motion_art.py","attachment.py","extra_attachments.py","README.md","README.ru.md","AUDIT.md","wardrobe_art.py","WARDROBE_UPDATE.md","anatomy.py","anatomy_landmarks.json","wardrobe_audit.py","ANATOMY_UPDATE.md","RUNTIME_UPDATE.md","CONTRIBUTING.md","RELEASE_NOTES.md","games.json.dist","outcomes.txt.dist"])
art_files=set(["attachment-v3.txt","attachment-v4.txt","bowtie.png","cap.png","crown.png","glasses.png","hat.png","headphones.png","rain.png","scarf.png","snow.png","sun.png","worn-bowtie.png","worn-cap.png","worn-crown.png","worn-glasses.png","worn-hat.png","worn-headphones.png","worn-scarf.png","LICENSE","README.md","wardrobe-v5.txt","battery.png","charge.png","music.png","sand.png"])
paths=[]
for name in items:
    if not isinstance(name,str):sys.exit('Invalid install manifest entry')
    p=Path(name)
    if p.is_absolute() or '..' in p.parts or len(p.parts)>2 or not p.parts:sys.exit('Invalid install manifest path')
    if len(p.parts)==2 and p.parts[0] not in ('frames','art'):sys.exit('Invalid install subdirectory')
    if len(p.parts)==1 and p.name not in root_files:sys.exit('Unrecognized root install entry')
    if len(p.parts)==2 and p.parts[0]=='art' and p.name not in art_files and not re.fullmatch(r'(?:atlas|icon|layer|wardrobe)-[a-z0-9_-]+\.(?:png|svg)|(?:work|dance)-[0-9]{2}\.png',p.name):sys.exit('Unrecognized artwork entry')
    if len(p.parts)==2 and p.parts[0]=='frames' and not re.fullmatch(r'[a-zA-Z0-9_-]+\.png',p.name):sys.exit('Unrecognized frame entry')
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
