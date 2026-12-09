"""Additional fitted poses, including original reaction sprite sheets.
All landmarks refer to the original unmirrored 128px drawings. The accessory
geometry is rendered in head-local space and rigidly mapped onto each pose.
"""
from pathlib import Path
import math,re
from PIL import Image,ImageChops
from attachment import Pose, render_layer, KEYS, family
from functools import lru_cache

# (head x, head y, head width, head rotation clockwise, facing)
CLIMB=[(22,25,29,0,-1),(39,25,34,0,-1),(29,25,31,0,-1),(26,25,31,0,-1),(26,25,31,0,-1),(39,25,34,0,-1),(22,25,29,0,-1),(39,25,34,0,-1)]
SLEEP=[(61,41,32,0,0),(60,41,32,0,0),(61,42,35,0,0),(57,49,36,-17,0),(46,63,38,-43,0)]
PUSH=[(66,55,23,0,-1),(70,48,23,0,-1),(77,42,24,32,1),(91,66,33,80,1),(88,35,36,32,1),(61,37,37,0,1)]
# Calibrated head poses for the three distinct drawings in the fan sequence.
FAN_FRONT=(50,38,38,-8,0)
FAN_BACK=(54,53,43,-105,0)
FAN_SIDE=(59,33,32,0,-1)
SLIDE=(77,50,32,49,-1)
# Measured key poses from the original 150-frame laugh sheet. Beak registration
# below tracks individual frames between key poses, even with closed eyes.
LAUGH=[(0,63,32,0),(5,63,32,0),(10,60,34,0),(15,58,35,0),(20,57,34,0),(25,58,35,0),(30,65,28,0),(35,84,33,38),(40,93,43,55),(45,94,48,58),(50,96,52,65),(55,96,60,76),(60,95,58,72),(65,94,52,63),(70,93,45,55),(75,95,51,63),(80,96,60,76),(85,96,60,76),(90,94,51,63),(95,94,47,58),(100,95,49,60),(105,96,61,76),(110,95,63,77),(115,89,44,49),(120,80,31,24),(125,66,32,6),(130,61,32,0),(135,60,36,0),(140,61,32,0),(145,63,32,0),(149,63,32,0)]
REACTIONS={'victory-30':94,'laugh-30':150}

def extra_names(frames):
    return [p.stem for p in sorted(frames.glob('*.png')) if not family(p.stem) and p.stem not in (*REACTIONS,'v29_ball','v29_fish')]

def reaction_names():
    return [f'{name}-{i:03}' for name,n in REACTIONS.items() for i in range(n)]

def interp(keys,n):
    for a,b in zip(keys,keys[1:]):
        if a[0]<=n<=b[0]:
            t=(n-a[0])/(b[0]-a[0]);return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    return keys[-1][1:]

def beak(base,x,y,r=14):
    # A local search near the predicted mouth, never the feet or heart/laser effects.
    points=[];pix=base.load()
    for yy in range(max(0,int(y-r)),min(128,int(y+r+1))):
        for xx in range(max(0,int(x-r)),min(128,int(x+r+1))):
            R,G,B,A=pix[xx,yy]
            if A>150 and R>140 and G>75 and G>1.45*B and R>1.05*G and (xx-x)**2+(yy-y)**2<r*r:
                points.append((xx,yy))
    if len(points)<7:return x,y
    return sum(p[0] for p in points)/len(points),sum(p[1] for p in points)/len(points)

def front(base):
    # Standing poses (including victory jumps) have a beak in the upper half.
    x,y=beak(base,60,40,24)
    return (x+3,y-11,32,0,0)

def pose(base,name):
    n=int(re.search(r'\d+$',name).group()) if re.search(r'\d+$',name) else 0
    if name.startswith('climb'):return CLIMB[n]
    if name.startswith('sleep'):return SLEEP[n]
    if name.startswith('push'):return PUSH[n]
    if name.startswith('v29_slide') or name=='slide0':return SLIDE
    if name.startswith('v29_fan'):return FAN_BACK if 2<=n<=10 else FAN_SIDE if 14<=n<=22 else FAN_FRONT
    if name=='fan0':return FAN_SIDE
    if name.startswith('laugh-30-'):
        x,y,angle=interp(LAUGH,n);a=math.radians(angle);dx=-math.sin(a)*12;dy=math.cos(a)*12
        bx,by=beak(base,x+dx,y+dy,13)
        return (bx-dx,by-dy,34,angle,0)
    if name.startswith('victory-30-'):return front(base)
    return front(base)

@lru_cache(maxsize=3)
def template(art,facing):
    if facing==-1:eyes=((55,40),);neck=(61,56)
    elif facing==1:eyes=((73,40),);neck=(67,56)
    else:eyes=((57,40),(70,40));neck=(62,57)
    p=Pose((64,40),21,34,eyes,neck,26,0,facing)
    opaque=Image.new('RGBA',(128,128),(0,0,0,255))
    return tuple((key,render_layer(opaque,p,key,art)) for key in KEYS)

def layers(base,name,art):
    hx,hy,w,angle,facing=pose(base,name)
    a=math.radians(angle);c,s=math.cos(a),math.sin(a)
    scale=w/34;cx,cy=64,40
    inv=(c/scale,s/scale,cx-(c*hx+s*hy)/scale,-s/scale,c/scale,cy+(s*hx-c*hy)/scale)
    # Protect the beak without using it as the position of the glasses.
    mask=Image.new('L',base.size,255)
    mask.putdata([0 if A>120 and R>130 and G>65 and G>1.6*B and R>1.05*G else 255 for R,G,B,A in base.getdata()])
    for key,original in template(art,facing):
        mapping=inv
        if key in ('hat','cap','crown'):
            # Fit the hat around its contact edge, not by shifting it away
            # from the skull. The original climb and jump frames have little
            # headroom; keep the full outline inside their 128px cells.
            px,py=64,31
            ax=hx+scale*(c*(px-cx)-s*(py-cy));ay=hy+scale*(s*(px-cx)+c*(py-cy))
            left,top,right,bottom=original.getchannel('A').getbbox()
            fit=1.
            for x,y in ((left,top),(left,bottom),(right,top),(right,bottom)):
                dx=scale*(c*(x-px)-s*(y-py));dy=scale*(s*(x-px)+c*(y-py))
                if dx>0:fit=min(fit,(126-ax)/dx)
                elif dx<0:fit=min(fit,(ax-1)/-dx)
                if dy>0:fit=min(fit,(126-ay)/dy)
                elif dy<0:fit=min(fit,(ay-1)/-dy)
            z=scale*max(.2,fit)
            mapping=(c/z,s/z,px-(c*ax+s*ay)/z,-s/z,c/z,py+(s*ax-c*ay)/z)
        layer=original.transform((128,128),Image.Transform.AFFINE,mapping,resample=Image.Resampling.BICUBIC)
        if key in ('scarf','bowtie','glasses'):
            alpha=ImageChops.multiply(layer.getchannel('A'),mask)
            if key!='glasses':alpha=ImageChops.multiply(alpha,base.getchannel('A'))
            layer.putalpha(alpha)
        yield key,layer

def render_extra(root):
    frames=root/'frames';art=root/'art'
    for name in extra_names(frames):
        with Image.open(frames/(name+'.png')) as im:base=im.convert('RGBA')
        for key,layer in layers(base,name,art):layer.save(art/f'layer-{key}-{name}.png',optimize=True)
    for sheet,count in REACTIONS.items():
        with Image.open(frames/(sheet+'.png')) as im:atlas=im.convert('RGBA')
        for n in range(count):
            x=n%10*128;y=n//10*128;name=f'{sheet}-{n:03}'
            base=atlas.crop((x,y,x+128,y+128))
            for key,layer in layers(base,name,art):layer.save(art/f'layer-{key}-{name}.png',optimize=True)
    (art/'attachment-v4.txt').write_text('all original poses and reaction frames v4\n')
