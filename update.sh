#!/usr/bin/env bash
set -euo pipefail
if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: bash update.sh /path/to/tux-desktop-pet-v1.3.zip [install-directory]" >&2
  exit 2
fi
here=$(cd -- "$(dirname -- "$0")" && pwd)
base=$1
dest=${2:-$HOME/.local/share/tux-desktop-pet}
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
python3 - "$base" "$here" "$tmp" <<'PY'
import hashlib, pathlib, shutil, sys, zipfile
base, here, temp = map(pathlib.Path, sys.argv[1:])
digest=hashlib.sha256()
with base.open("rb") as f:
    for chunk in iter(lambda: f.read(1024*1024), b""):
        digest.update(chunk)
if digest.hexdigest() != "d336b39735e72bbc8ec4e41f5828fb075cb1c4dcde1d477e6a65f83c44db5ee9":
    raise SystemExit("Wrong v1.3 archive checksum. No changes made.")
with zipfile.ZipFile(base) as z:
    if z.testzip() is not None:
        raise SystemExit("Damaged v1.3 archive")
    z.extractall(temp)
src = temp / "tux-desktop-pet"
for name in ("shell.qml", "WardrobePanel.qml", "life.py", "toy.py", "start.sh"):
    shutil.copyfile(here / "payload" / name, src / name)
for name in ("README.md", "README.ru.md", "CHANGELOG.md", "RELEASE_NOTES.md", "ASSET_CREDITS.md"):
    shutil.copyfile(here / name, src / name)
PY
bash "$tmp/tux-desktop-pet/install.sh" "$dest"
