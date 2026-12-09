"""Rebuild only the three public cap accessories, retaining the existing atlas map."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import wardrobe_art as w

keys = {"cap", "cap_white", "baseball"}
selection = [row for row in w.CATALOG if row[0] in keys]
assert {row[0] for row in selection} == keys
mapping = json.loads((ROOT / "wardrobe_atlas.json").read_text())
assert len(mapping) == 599
pages = defaultdict(dict)
for name, (page, col, row) in mapping.items():
    pages[page][row * 4 + col] = name
assert len(pages) == 83
for page, poses in pages.items():
    assert sorted(poses) == list(range(len(poses)))
    w.render_page((ROOT, page, [poses[i] for i in sorted(poses)], selection))
manifest = ROOT / "wardrobe.sha256"
rows = []
seen = set()
for line in manifest.read_text().splitlines():
    old, name = line.split("  ", 1)
    assert name not in seen
    seen.add(name)
    new = hashlib.sha256((ROOT / "art" / name).read_bytes()).hexdigest()
    is_cap = any(name.startswith("atlas-" + k + "-") or name == "icon-" + k + ".png" for k in keys)
    if not is_cap:
        assert new == old, name
    rows.append(new + "  " + name)
assert len(rows) == 3360
manifest.write_text("\n".join(rows) + "\n")
print("PASS: 599 poses, 83 pages per cap, 3 caps; all non-cap assets unchanged")
