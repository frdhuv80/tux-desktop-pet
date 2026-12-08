"""Verify generated assets and every supported movement frame."""
import sys, hashlib
from pathlib import Path
from PIL import Image
root=Path(sys.argv[1])
sys.path.insert(0,str(root))
import motion_art as m
art=root/'art'
names=[p.stem for p in [*(root/'frames').glob('*.png'),*art.glob('work-*.png')] if m.pose_kind(p.stem)]
dances=[f'dance-{n:02}' for n in range(m.N)]
assert all(f'walk{n}' in names for n in range(7))
assert all(f'run{n}' in names for n in range(7))
assert all(f'work-{n:02}' in names for n in range(36))
for key in m.KEYS:
    for name in names+dances:
        p=art/f'dress-{key}-{name}.png'
        with Image.open(p) as im:
            assert im.size==(128,128) and im.mode=='RGBA',p
            im.verify()
    for name in ('walk0','walk6','run0','idle0'):
        base=root/'frames'/f'{name}.png'
        dressed=art/f'dress-{key}-{name}.png'
        assert Image.open(base).convert('RGBA').tobytes()!=Image.open(dressed).tobytes(),(key,name)
for name in dances:
    with Image.open(art/f'{name}.png') as im:
        assert im.size==(128,128) and im.mode=='RGBA'
        im.verify()
assert len({hashlib.sha256((art/f'{name}.png').read_bytes()).digest() for name in dances})>=36
print(f'OK: {len(names)} source poses and {len(dances)} dance frames for each of {len(m.KEYS)} accessories')
