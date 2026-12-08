# Maintainer: trinadcatyi
pkgname=tux-desktop-pet-git
pkgver=1.2.1.r0.gfb74b6e
pkgrel=1
pkgdesc='Interactive Tux desktop pet for Hyprland with local game result OCR'
arch=('any')
url='https://github.com/trinadcatyi/tux-desktop-pet'
license=('MIT')
depends=('bash' 'python' 'quickshell' 'hyprland' 'grim' 'tesseract' 'tesseract-data-eng' 'tesseract-data-rus')
makedepends=('git' 'python-pillow')
optdepends=('playerctl: music reactions' 'libcanberra: optional desktop sounds' 'tesseract-data-deu: German OCR' 'tesseract-data-spa: Spanish OCR' 'tesseract-data-jpn: Japanese OCR' 'tesseract-data-chi_sim: Chinese OCR')
provides=('tux-desktop-pet')
conflicts=('tux-desktop-pet')
_branch=feat/v1.4-motion
source=("tux-desktop-pet::git+https://github.com/trinadcatyi/tux-desktop-pet.git#branch=${_branch}"
        'tux-frames-v1.2.zip::https://github.com/trinadcatyi/tux-desktop-pet/releases/download/v1.2/tux-desktop-pet.zip')
noextract=('tux-frames-v1.2.zip')
sha256sums=('SKIP' '8f5616224ec81dafaa4ec75ca418c4d731c1307adfd9b3add0de8156e231cf89')
pkgver() {
  cd "$srcdir/tux-desktop-pet"
  git describe --long --tags --match 'v[0-9]*' | sed 's/^v//;s/-\([0-9]*\)-g/.r\1.g/;s/-/./g'
}
prepare() {
  cd "$srcdir/tux-desktop-pet"
  python3 - "$srcdir/tux-frames-v1.2.zip" <<'PY'
import hashlib, sys, zipfile
from pathlib import Path
frames=Path('frames')
frames.mkdir(exist_ok=True)
with zipfile.ZipFile(sys.argv[1]) as z:
    for row in Path('frames.sha256').read_text().splitlines():
        digest,name=row.split('  ',1)
        assert Path(name).name==name
        data=z.read('tux-desktop-pet/frames/'+name)
        assert hashlib.sha256(data).hexdigest()==digest, name
        (frames/name).write_bytes(data)
PY
  python3 fit_outfits.py
  python3 make_work.py
  python3 motion_art.py
}
check() {
  cd "$srcdir/tux-desktop-pet"
  python3 -B tests/test_gamewatch.py
  python3 -B tests/test_life.py
}
package() {
  cd "$srcdir/tux-desktop-pet"
  local dest="$pkgdir/usr/share/tux-desktop-pet"
  install -dm755 "$dest/frames" "$dest/art"
  install -m644 shell.qml motion.js WardrobePanel.qml gamewatch.py toy.py life.py fit_outfits.py make_work.py motion_art.py attachment.py outcomes.txt games.json shell.nix README.md README.ru.md SECURITY.md PRIVACY.md ASSET_CREDITS.md frames.sha256 "$dest/"
  install -m755 start.sh "$dest/start.sh"
  install -m644 frames/*.png "$dest/frames/"
  install -m644 art/*.png art/LICENSE art/README.md art/attachment-v3.txt "$dest/art/"
  install -Dm755 packaging/tux-desktop-pet "$pkgdir/usr/bin/tux-desktop-pet"
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
