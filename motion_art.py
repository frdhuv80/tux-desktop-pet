"""Generate fitted transparent clothing layers for each moving frame; preserve original assets."""
from pathlib import Path
from PIL import Image
import math, re
ROOT=Path(__file__).resolve().parent
KEYS=('glasses','headphones','hat','cap','crown','scarf','bowtie')
N=48
S=4
SIZE=128

from attachment import family as pose_kind, pose_for, render_layer

def dance(im,n):
    # Planted groove: shoulders, flippers and alternating feet move without a whole-body hop.
    t=2*math.pi*n/N
    mesh=[];step=8
    def sample(x,y):
        head=max(0,min(1,(110-y)/65));sway=(3.2*math.sin(2*t)+.8*math.sin(t))*head
        flipper=math.exp(-((y-72)/18)**2)*math.exp(-((abs(x-64)-24)/12)**2)
        wing=(1 if x>64 else -1)*flipper*(3.8*math.sin(4*t)+.8*math.cos(t))
        tap=max(0,min(1,(y-78)/25))*max(0,math.cos(2*t)*(1 if x<64 else -1))*(3.2+.6*math.sin(t))
        return (x-sway-wing,y+tap)
    for y in range(0,128,step):
        for x in range(0,128,step):
            pts=[sample(x,y),sample(x,y+step),sample(x+step,y+step),sample(x+step,y)]
            mesh.append(((x,y,x+step,y+step),tuple(v for p in pts for v in p)))
    return im.transform((128,128),Image.Transform.MESH,mesh,resample=Image.Resampling.BICUBIC)

def render(root=ROOT):
    art=root/'art';frames=root/'frames'
    for p in sorted([*frames.glob('*.png'),*art.glob('work-*.png')]):
        kind=pose_kind(p.stem)
        if not kind:continue
        with Image.open(p) as im:base=im.convert('RGBA')
        if base.size!=(128,128):raise ValueError(f'Unexpected frame size: {p}')
        pose=pose_for(base,p.stem)
        for k in KEYS:render_layer(base,pose,k,art).save(art/f'layer-{k}-{p.stem}.png',optimize=True)
    # Inventory icons are the exact fitted pieces, not mismatched stock PNGs.
    for k in KEYS:
        fitted=Image.open(art/f'layer-{k}-idle0.png').convert('RGBA')
        icon=fitted.crop(fitted.getbbox())
        icon.save(art/f'icon-{k}.png',optimize=True)
    base=Image.open(frames/'idle0.png').convert('RGBA')
    outfits={k:Image.open(art/f'layer-{k}-idle0.png').convert('RGBA') for k in KEYS}
    for n in range(N):
        name=f'dance-{n:02}'
        dance(base,n).save(art/f'{name}.png',optimize=True)
        for k,im in outfits.items():dance(im,n).save(art/f'layer-{k}-{name}.png',optimize=True)
    (art/'attachment-v3.txt').write_text('pose-specific attachments v3\n')

if __name__=='__main__':render()
