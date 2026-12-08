#!/usr/bin/env bash
# Установка без sudo / Install without sudo.
set -euo pipefail
if (( $# > 1 )); then
    echo 'Использование / Usage: bash install.sh [destination]' >&2
    exit 2
fi
command -v python3 >/dev/null || { echo 'Нужен Python 3 / Python 3 is required' >&2; exit 1; }
exec python3 - "$(cd -- "$(dirname -- "$0")" && pwd)" "${1:-$HOME/.local/share/tux-desktop-pet}" <<'PY'
from pathlib import Path
import hashlib
import io
import os
import shutil
import sys
import tempfile
import zipfile
from urllib.request import urlopen

source, destination = (Path(p).resolve() for p in sys.argv[1:])
files = ('install.sh', 'start.sh', 'shell.qml', 'motion.js', 'WardrobePanel.qml', 'shell.nix', 'gamewatch.py',
         'toy.py', 'life.py', 'fit_outfits.py', 'make_work.py', 'motion_art.py', 'attachment.py', 'outcomes.txt', 'games.json', 'README.md', 'README.ru.md', 'SECURITY.md', 'PRIVACY.md', 'ASSET_CREDITS.md', 'LICENSE', 'frames.sha256')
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
        shutil.copytree(source / 'art', art)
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
        # Release ZIPs already carry the prepared PNGs. Clones generate them once.
        if not all((art / ('worn-' + k + '.png')).is_file() for k in ('glasses','headphones','hat','cap','crown','scarf','bowtie')):
            import subprocess
            try:
                subprocess.run([sys.executable, str(stage / 'fit_outfits.py')], check=True)
            except subprocess.CalledProcessError:
                raise ValueError('Install Pillow (python-pillow) to prepare wardrobe assets from source')
        if not all((art / f'work-{n:02}.png').is_file() for n in range(36)):
            import subprocess
            try:
                subprocess.run([sys.executable, str(stage / 'make_work.py')], check=True)
            except subprocess.CalledProcessError:
                raise ValueError('Install Pillow (python-pillow) to prepare typing sprites from source')
        # Check every expected dressed frame, not just a sentinel file.
        import re
        names = [p.stem for p in [*frames.glob('*.png'), *art.glob('work-*.png')]
                 if re.fullmatch(r'(?:(?:idle|blink|petlove|v29_chew|v29_sulk|v29_stretch|walk|v29_carry|run|jump|fall|fly)[0-9]+|sleep[01]|work-[0-9]{2})', p.stem)]
        dances = [f'dance-{n:02}' for n in range(48)]
        expected = [f'{name}.png' for name in dances] + [
            f'layer-{key}-{name}.png' for key in ('glasses','headphones','hat','cap','crown','scarf','bowtie')
            for name in names+dances]
        expected += [f'icon-{key}.png' for key in ('glasses','headphones','hat','cap','crown','scarf','bowtie')]
        if not all((art / name).is_file() for name in expected) or not (art / 'attachment-v3.txt').is_file():
            import subprocess
            try:
                subprocess.run([sys.executable, str(stage / 'motion_art.py')], check=True)
            except subprocess.CalledProcessError:
                raise ValueError('Install Pillow (python-pillow) to prepare moving wardrobe sprites')
        if not all((art / name).is_file() for name in expected):
            raise ValueError('Moving wardrobe frames are incomplete')
        destination.mkdir(parents=True, exist_ok=True)
        (destination / 'frames').mkdir(exist_ok=True)
        (destination / 'art').mkdir(exist_ok=True)
        for item in [*(stage / name for name in files), *frames.iterdir(), *art.iterdir()]:
            relative = item.relative_to(stage)
            target = destination / relative
            if item.name in configs and target.exists():
                target = target.with_name(target.name + '.dist')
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
    import shlex
    # Register the wardrobe shortcut only for the user's current Hyprland session.
    # Do not overwrite another application's shortcut or edit arbitrary configs.
    import subprocess, json
    if os.environ.get('HYPRLAND_INSTANCE_SIGNATURE') and shutil.which('hyprctl'):
        try:
            bindings = json.loads(subprocess.check_output(['hyprctl','-j','binds'], text=True, timeout=4))
            command = 'bash ' + shlex.quote(str(destination / 'start.sh')) + ' --wardrobe'
            matches = [b for b in bindings if b.get('modmask') == 72 and str(b.get('key','')).upper() == 'A' and b.get('submap','') in ('','default')]
            if any(b.get('dispatcher') == 'exec' and '--wardrobe' in str(b.get('arg','')) and 'tux-desktop-pet' in str(b.get('arg','')) for b in matches):
                print('Win + Alt + A: already configured')
            elif matches:
                print('Win + Alt + A: already used by another binding; not overwritten')
            else:
                result = subprocess.run(['hyprctl','keyword','bind','SUPER ALT, A, exec, '+command],capture_output=True,text=True,timeout=4)
                if result.returncode == 0 and result.stdout.strip() == 'ok':
                    print('Win + Alt + A: enabled for this session')
                else:
                    print('Win + Alt + A: Hyprland rejected runtime binding; middle-click works')
        except (OSError, ValueError, subprocess.SubprocessError):
            print('Win + Alt + A: could not register; middle-click works')
    print('Установлено / Installed:', destination)
    print('Настройки сохранены; новые образцы: *.dist / Existing settings kept; new defaults: *.dist')
    print('Запуск / Run: bash ' + shlex.quote(str(destination / 'start.sh')))
except (OSError, ValueError, zipfile.BadZipFile) as error:
    sys.exit('Ошибка установки / Installation failed: ' + str(error))
PY
