#!/usr/bin/env bash
# Установка без sudo / Install without sudo.
set -euo pipefail
if (( $# > 1 )); then
    echo 'Использование / Usage: bash install.sh [destination]' >&2
    exit 2
fi
if ! command -v python3 >/dev/null; then
    if [[ -z "${TUX_INSTALL_IN_SHELL:-}" ]] && command -v nix-shell >/dev/null;then
        cd -- "$(dirname -- "$0")"
        export TUX_INSTALL_IN_SHELL=1 TUX_INSTALL_TARGET="${1:-$HOME/.local/share/tux-desktop-pet}"
        exec nix-shell ./shell.nix --run 'exec bash ./install.sh "$TUX_INSTALL_TARGET"'
    fi
    echo 'Нужен Python 3 / Python 3 is required' >&2;exit 1
fi
exec python3 - "$(cd -- "$(dirname -- "$0")" && pwd)" "${1:-$HOME/.local/share/tux-desktop-pet}" <<'PY'
from pathlib import Path
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import zipfile
from urllib.request import urlopen

source=Path(sys.argv[1]).resolve()
requested=Path(sys.argv[2]).expanduser().absolute()
if requested.is_symlink():sys.exit("Refusing symlinked install destination")
destination=requested.resolve()
files = ["install.sh","uninstall.sh","start.sh","shell.qml","motion.js","WardrobePanel.qml","WeatherLayer.qml","weather.js","shell.nix","gamewatch.py","toy.py","life.py","outcomes.txt","games.json","SECURITY.md","PRIVACY.md","ASSET_CREDITS.md","LICENSE","frames.sha256","wardrobe_catalog.json","wardrobe_atlas.json","wardrobe.js","WardrobeOverlay.qml","wardrobe.sha256","anatomy_debug.js","WardrobeDebug.qml","CHANGELOG.md"]
obsolete_root = set(["fit_outfits.py","make_work.py","motion_art.py","attachment.py","extra_attachments.py","README.md","README.ru.md","AUDIT.md","wardrobe_art.py","WARDROBE_UPDATE.md","anatomy.py","anatomy_landmarks.json","wardrobe_audit.py","ANATOMY_UPDATE.md","RUNTIME_UPDATE.md","CONTRIBUTING.md","RELEASE_NOTES.md"])
obsolete_art = set(["attachment-v3.txt","attachment-v4.txt","bowtie.png","cap.png","crown.png","glasses.png","hat.png","headphones.png","rain.png","scarf.png","snow.png","sun.png","worn-bowtie.png","worn-cap.png","worn-crown.png","worn-glasses.png","worn-hat.png","worn-headphones.png","worn-scarf.png"])
configs = ('outcomes.txt', 'games.json')
release_url = 'https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.2/tux-desktop-pet.zip'
release_size = 5169173
release_sha256 = '8f5616224ec81dafaa4ec75ca418c4d731c1307adfd9b3add0de8156e231cf89'
try:
    if source == destination:
        raise ValueError('Запусти установщик из отдельной папки / Run installer from a separate folder')
    with tempfile.TemporaryDirectory(prefix='tux-install-') as temporary:
        stage = Path(temporary)
        for name in files:
            shutil.copyfile(source / name, stage / name)
        art = stage / 'art'
        art.mkdir()
        # Prepared runtime only; source art and generators stay in the checkout.
        import re
        for p in (source/'art').iterdir():
            if p.name in ('LICENSE','README.md','wardrobe-v5.txt','battery.png','charge.png','music.png','sand.png') or re.fullmatch(r'(?:atlas|icon)-[a-z0-9_-]+\.png',p.name) or re.fullmatch(r'(?:work|dance)-[0-9]{2}\.png',p.name):
                if p.is_symlink() or not p.is_file():raise ValueError('Unexpected art path: '+p.name)
                shutil.copyfile(p,art/p.name)
        for name in ('LICENSE','README.md','wardrobe-v5.txt','battery.png','charge.png','music.png','sand.png',*[f'work-{n:02}.png' for n in range(36)],*[f'dance-{n:02}.png' for n in range(48)]):
            if not (art/name).is_file():raise ValueError('Missing prepared runtime asset: '+name)
        frames = stage / 'frames'
        frames.mkdir()
        if (source / 'frames').is_dir():
            for frame in (source / 'frames').glob('*.png'):
                shutil.copyfile(frame, frames / frame.name)
        else:
            with urlopen(release_url, timeout=30) as response:
                payload = response.read(release_size + 1)
            if len(payload) != release_size or hashlib.sha256(payload).hexdigest() != release_sha256:
                raise ValueError('Архив релиза повреждён / Release archive failed verification')
            with zipfile.ZipFile(io.BytesIO(payload)) as archive:
                prefix = 'tux-desktop-pet/frames/'
                for entry in archive.infolist():
                    if entry.filename.startswith(prefix):
                        name = entry.filename[len(prefix):]
                        if name and '/' not in name and '\\' not in name and name.endswith('.png'):
                            (frames / name).write_bytes(archive.read(entry))
        # Verify all frames before touching an existing installation.
        manifest = (stage / 'frames.sha256').read_text().splitlines()
        if not manifest:
            raise ValueError('Пустой список кадров / Empty frame manifest')
        for row in manifest:
            digest, name = row.split('  ', 1)
            if Path(name).name != name or not (frames / name).is_file():
                raise ValueError('Отсутствует кадр / Missing frame: ' + name)
            if hashlib.sha256((frames / name).read_bytes()).hexdigest() != digest:
                raise ValueError('Повреждён кадр / Damaged frame: ' + name)
        # A v1.6 package carries all padded overlays. Verify the entire set before installing.
        import re
        catalog=json.loads((stage/'wardrobe_catalog.json').read_text())
        keys=[item['key'] for item in catalog]
        if len(keys)!=len(set(keys)) or any(not re.fullmatch(r'[a-z][a-z0-9_]*',key) for key in keys):
            raise ValueError('Invalid wardrobe catalog')
        names=[p.stem for p in frames.glob('*.png') if p.stem not in ('victory-30','laugh-30','v29_ball','v29_fish')]
        names += [f'{sheet}-{n:03}' for sheet,count in (('victory-30',94),('laugh-30',150)) for n in range(count)]
        names += [f'work-{n:02}' for n in range(36)]+[f'dance-{n:02}' for n in range(48)]
        mapping=json.loads((stage/'wardrobe_atlas.json').read_text())
        if set(mapping)!=set(names):raise ValueError('Wardrobe atlas pose map does not match sprites')
        if any(not isinstance(t,list) or len(t)!=3 or not isinstance(t[0],str) or not re.fullmatch(r'[a-z0-9_-]+',t[0]) or type(t[1]) is not int or not 0<=t[1]<4 or type(t[2]) is not int or not 0<=t[2]<2 for t in mapping.values()):
            raise ValueError('Invalid wardrobe atlas tile coordinates')
        if len({tuple(t) for t in mapping.values()})!=len(mapping):raise ValueError('Duplicate wardrobe atlas tiles')
        pages={t[0] for t in mapping.values()}
        expected={f'atlas-{key}-{page}.png' for key in keys for page in pages}
        expected.update(f'icon-{key}.png' for key in keys)
        seen=set()
        for row in (stage/'wardrobe.sha256').read_text().splitlines():
            digest,name=row.split('  ',1)
            if name not in expected or name in seen or not re.fullmatch(r'[a-f0-9]{64}',digest):
                raise ValueError('Invalid wardrobe manifest: '+name)
            if not (art/name).is_file() or hashlib.sha256((art/name).read_bytes()).hexdigest()!=digest:
                raise ValueError('Missing or damaged wardrobe asset: '+name)
            seen.add(name)
        if seen!=expected or not (art/'wardrobe-v5.txt').is_file():
            raise ValueError('Incomplete wardrobe package; use the prepared ZIP or run wardrobe_art.py')
        for sub in ('frames','art'):
            if (destination/sub).is_symlink():raise ValueError('Refusing symlinked install subdirectory: '+sub)
        destination.mkdir(parents=True, exist_ok=True)
        (destination / 'frames').mkdir(exist_ok=True)
        (destination / 'art').mkdir(exist_ok=True)
        installed=[]
        previous=[]
        old_manifest=destination/'.tux-install-manifest.json'
        if old_manifest.is_file() and not old_manifest.is_symlink():
            try:
                previous=json.loads(old_manifest.read_text())
                if not isinstance(previous,list):previous=[]
            except (ValueError,OSError):previous=[]
        for item in [*(stage / name for name in files), *frames.iterdir(), *art.iterdir()]:
            relative = item.relative_to(stage)
            target = destination / relative
            if item.name in configs and target.exists():
                target = target.with_name(target.name + '.dist')
            installed.append(str(target.relative_to(destination)))
            # Replace each complete file atomically, including on repeated installs.
            fd, pending = tempfile.mkstemp(prefix='.tux-', dir=target.parent)
            try:
                with os.fdopen(fd, 'wb') as output, item.open('rb') as data:
                    shutil.copyfileobj(data, output)
                os.chmod(pending, 0o755 if item.suffix == '.sh' else 0o644)
                os.replace(pending, target)
            finally:
                if os.path.exists(pending):
                    os.unlink(pending)
        # Remove only obsolete generated overlays recorded by a previous installation.
        # Never remove user configuration or untracked files.
        installed_set=set(installed)
        for rel in previous:
            if not isinstance(rel,str) or rel in installed_set:continue
            if rel in obsolete_root or rel in {'art/'+name for name in obsolete_art} or re.fullmatch(r'art/(?:layer|atlas|wardrobe)-[a-z0-9_-]+\.(?:png|svg)',rel):
                old=destination/rel
                if old.is_file() and not old.is_symlink():old.unlink()
        manifest=destination/'.tux-install-manifest.json'
        fd,pending=tempfile.mkstemp(prefix='.tux-manifest-',dir=destination)
        try:
            with os.fdopen(fd,'w') as output:json.dump(installed,output)
            os.replace(pending,manifest)
        finally:
            if os.path.exists(pending):os.unlink(pending)
    import shlex
    import subprocess
    subprocess.run([sys.executable,str(destination/'life.py'),'bind-wardrobe',str(destination/'start.sh')],check=False)
    print('Установлено / Installed:', destination)
    print('Настройки сохранены; новые образцы: *.dist / Existing settings kept; new defaults: *.dist')
    print('Запуск / Run: bash ' + shlex.quote(str(destination / 'start.sh')))
except (OSError, ValueError, zipfile.BadZipFile) as error:
    sys.exit('Ошибка установки / Installation failed: ' + str(error))
PY
