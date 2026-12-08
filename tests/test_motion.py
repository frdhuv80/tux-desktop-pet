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
        p=art/f'layer-{key}-{name}.png'
        with Image.open(p) as im:
            assert im.size==(128,128) and im.mode=='RGBA',p
            im.verify()
    for name in ('walk0','walk6','run0','idle0'):
        base=root/'frames'/f'{name}.png'
        dressed=art/f'layer-{key}-{name}.png'
        original=Image.open(base).convert('RGBA')
        layer=Image.open(dressed).convert('RGBA')
        assert layer.getchannel('A').getextrema()[0]==0
        assert Image.alpha_composite(original,layer).tobytes()!=original.tobytes(),(key,name)
for name in dances:
    with Image.open(art/f'{name}.png') as im:
        assert im.size==(128,128) and im.mode=='RGBA'
        im.verify()
assert len({hashlib.sha256((art/f'{name}.png').read_bytes()).digest() for name in dances})>=36
print(f'OK: {len(names)} source poses and {len(dances)} dance frames for each of {len(m.KEYS)} accessories')

for name in ('idle0','walk0','walk6','run3','dance-12','work-12'):
    base=(art if '-' in name else root/'frames')/f'{name}.png'
    image=Image.open(base).convert('RGBA')
    for key in ('scarf','glasses','headphones','crown'):
        layer=Image.open(art/f'layer-{key}-{name}.png').convert('RGBA')
        assert layer.getchannel('A').getbbox(),(name,key)
        image=Image.alpha_composite(image,layer)
    assert image.tobytes()!=Image.open(base).convert('RGBA').tobytes()
print('OK: combined four-slot outfits across walking, running, dance and work')
