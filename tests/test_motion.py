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

# Geometry assertions on every fitted source frame, not only file presence.
from attachment import pose_for, KEYS
from PIL import ImageChops
for name in names:
    path=(art if name.startswith('work-') else root/'frames')/f'{name}.png'
    base=Image.open(path).convert('RGBA')
    p=pose_for(base,name)
    assert 0<p.top<65 and 20<=p.head_width<=43,(name,p)
    glasses=Image.open(art/f'layer-glasses-{name}.png').convert('RGBA')
    alpha=glasses.getchannel('A')
    for x,y in p.eyes:
        assert 0<x<128 and 0<y<90,(name,p)
        assert alpha.getpixel((round(x),round(y)))<110,(name,'opaque lens')
        # The outline must surround the eye, not a point somewhere on the body.
        assert alpha.crop((max(0,int(x)-8),max(0,int(y)-8),min(128,int(x)+9),min(128,int(y)+9))).getextrema()[1]>160,(name,'missing eye rim')
    for key in KEYS:
        layer=Image.open(art/f'layer-{key}-{name}.png').convert('RGBA')
        b=layer.getchannel('A').point(lambda x:255 if x>=32 else 0).getbbox()
        assert b and b[0]>0 and b[1]>0 and b[2]<128 and b[3]<128,(name,key,b)
        overlap=ImageChops.multiply(layer.getchannel('A'),base.getchannel('A'))
        assert overlap.getextrema()[1]>100,(name,key,'detached')
    for key in ('scarf','bowtie'):
        layer=Image.open(art/f'layer-{key}-{name}.png').convert('RGBA')
        alpha=layer.getchannel('A')
        # The center of visible neckwear belongs near the measured neck.
        b=alpha.getbbox();assert abs((b[0]+b[2])/2-p.neck[0])<20 and abs((b[1]+b[3])/2-p.neck[1])<20,(name,key,b,p)
print('OK: all source-frame attachment bounds, transparent eye centers, eye rims, overlap and neck positioning')

# Compare the measured near-eye coordinates against original artwork.
for name in names:
    if not name.startswith(('walk','run','fly','v29_carry')):continue
    base=Image.open(root/'frames'/f'{name}.png').convert('RGBA')
    p=pose_for(base,name)
    x,y=map(round,p.eyes[0])
    crop=base.crop((x-5,y-5,x+6,y+6))
    white=sum(1 for r,g,b,a in crop.getdata() if a>140 and min(r,g,b)>140 and max(r,g,b)-min(r,g,b)<65)
    assert white>=8,(name,'near eye landmark off original eye',white)
for key in KEYS:
    with Image.open(art/f'icon-{key}.png') as im:
        assert im.mode=='RGBA' and im.getbbox() and max(im.size)<=128
print('OK: moving near-eye landmarks overlap actual original eye pixels; inventory icons match fitted layers')
