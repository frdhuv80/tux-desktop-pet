"""Bake fitted clothing into moving frames; preserve original assets."""
from pathlib import Path
from PIL import Image
import math, re
ROOT=Path(__file__).resolve().parent
KEYS=('glasses','headphones','hat','cap','crown','scarf','bowtie')
N=48
S=4
SIZE=128

def pose_kind(name):
    for kind,pattern in [('front',r'(?:idle|blink|petlove|v29_chew|v29_sulk|v29_stretch)\d+|sleep[01]|work-\d\d'),('side',r'(?:walk|v29_carry)\d+'),('run',r'run\d+'),('jump',r'(?:jump|fall)\d+'),('fly',r'fly\d+')]:
        if re.fullmatch(pattern,name):return kind
    return None

def beak(im,kind):
    pix=im.load();valid=set()
    for y in range(15,85):
        for x in range(128):
            r,g,b,a=pix[x,y]
            if a>90 and r>130 and g>65 and g>1.6*b and r>1.05*g:valid.add((x,y))
    comps=[]
    while valid:
        start=valid.pop();stack=[start];pts=[start]
        while stack:
            x,y=stack.pop()
            for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if p in valid:valid.remove(p);stack.append(p);pts.append(p)
        if len(pts)>=35:
            comps.append((sum(x for x,y in pts)/len(pts),sum(y for x,y in pts)/len(pts),len(pts)))
    if not comps:return None
    target={'front':(60,48),'side':(81,46),'run':(86,49),'jump':(55,50),'fly':(103,61)}[kind]
    return min(comps,key=lambda p:(p[0]-target[0])**2+(p[1]-target[1])**2)[:2]

def fitted(base,layer,key,kind,anchor):
    bx,by=anchor
    shift_x,shift_y,angle,scale_x={'front':(bx-59.6,by-47.8,0,1),'side':(bx-69,by-47.8,0,.83),'run':(bx-70,by-47.8,-12,.85),'jump':(bx-56,by-47.8,7,1),'fly':(bx-70,by-47.8,-24,.85)}[kind]
    if key in ('scarf','bowtie') and kind in ('side','run','fly'):shift_x-=4
    if key=='glasses' and kind in ('side','run','fly'):shift_x+=4;scale_x=.65
    crop=layer.crop(layer.getbbox());x0,y0,_,_=layer.getbbox()
    if key=='cap' and kind in ('side','run','fly'):crop=crop.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if scale_x!=1:crop=crop.resize((max(1,round(crop.width*scale_x)),crop.height),Image.Resampling.LANCZOS)
    outfit=Image.new('RGBA',(SIZE*S,SIZE*S))
    x=round((62+(x0/S-62)*scale_x+shift_x)*S);y=round((y0/S+shift_y)*S)
    outfit.alpha_composite(crop,(x,y))
    if angle:outfit=outfit.rotate(angle,resample=Image.Resampling.BICUBIC,center=((62+shift_x)*S,(40+shift_y)*S))
    out=base.copy();out.alpha_composite(outfit.resize((SIZE,SIZE),Image.Resampling.LANCZOS))
    return out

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
    layers={k:Image.open(art/f'worn-{k}.png').convert('RGBA') for k in KEYS}
    for p in sorted([*frames.glob('*.png'),*art.glob('work-*.png')]):
        kind=pose_kind(p.stem)
        if not kind:continue
        with Image.open(p) as im:base=im.convert('RGBA')
        if base.size!=(128,128):raise ValueError(f'Unexpected frame size: {p}')
        a=(59.6,47.8) if p.stem.startswith('work-') else beak(base,kind)
        if not a:a={'front':(59.6,47.8),'side':(81,46),'run':(86,49),'jump':(55,50),'fly':(103,61)}[kind]
        for k,layer in layers.items():fitted(base,layer,k,kind,a).save(art/f'dress-{k}-{p.stem}.png',optimize=True)
    base=Image.open(frames/'idle0.png').convert('RGBA')
    outfits={k:Image.open(art/f'dress-{k}-idle0.png').convert('RGBA') for k in KEYS}
    for n in range(N):
        name=f'dance-{n:02}'
        dance(base,n).save(art/f'{name}.png',optimize=True)
        for k,im in outfits.items():dance(im,n).save(art/f'dress-{k}-{name}.png',optimize=True)

if __name__=='__main__':render()
