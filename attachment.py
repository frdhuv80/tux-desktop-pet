"""Pose-aware clothing attachments for the original 128px Tux frames.

Coordinates use the unmirrored source image. Blink tracking uses the head
silhouette instead of eyelid pixels, so glasses never follow a closing eye.
All artwork is rendered at 4x and downsampled once at build time.
"""
from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
import math
import re

S=4
SIZE=128
KEYS=('glasses','headphones','hat','cap','crown','scarf','bowtie')
# Individual key poses, measured from the source art.
# Each tuple contains the visible near eye and optional far eye, neck
# center, neck width, head inclination, and facing (0=front, +/-1=side).
WALK=[
 (80,36,87,35,74,52,23,0,1),
 (77,36,85,35,72,52,23,0,1),
 (77,35,86,34,73,51,23,0,1),
 (77,36,87,35,73,52,23,0,1),
 (77,35,85,34,73,52,23,0,1),
 (77,35,85,34,72,51,23,0,1),
 (72,36,80,35,68,52,23,0,1)]
RUN=[
 (90,38,98,36,79,54,24,12,1),
 (81,38,89,36,72,54,24,12,1),
 (83,38,91,36,73,54,24,12,1),
 (82,37,91,35,73,53,24,12,1),
 (83,39,93,37,75,55,24,12,1),
 (82,39,91,37,73,55,24,12,1),
 (76,37,84,36,71,52,23,5,1)]
JUMP=[
 (52,43,38,42,57,56,24,0,-1),
 (52,39,43,38,54,54,23,0,-1),
 (66,37,51,39,64,53,25,-6,0),
 (71,38,54,40,64,55,26,-5,0),
 (61,40,46,39,61,55,25,3,0),
 (58,41,42,42,58,57,26,-3,0)]
FALL=[
 (55,38,46,36,55,53,24,0,-1),
 (53,44,37,42,58,58,25,12,-1),
 (71,48,None,None,58,71,23,42,1),
 (57,43,40,42,56,58,25,0,0)]
FLY=[
 (98,46,111,44,87,61,25,27,1),
 (99,49,111,47,89,64,25,29,1),
 (89,55,100,53,78,68,24,34,1),
 (90,56,101,54,79,69,24,34,1),
 (93,59,101,57,82,73,24,32,1),
 (92,56,102,54,81,70,24,32,1),
 (95,42,109,40,82,58,27,34,1),
 (99,44,111,42,87,60,26,30,1)]
# The dark head cap is distinct from the body in all supported families.
# Restrict exceptional poses to the head ROI, rather than wings or feet.
@dataclass(frozen=True)
class Pose:
    head: tuple
    top: float
    head_width: float
    eyes: tuple
    neck: tuple
    neck_width: float
    tilt: float
    facing: int

def family(name):
    if name.startswith('work-'):return 'front'
    if re.fullmatch(r'(?:idle|blink|petlove|v29_chew|v29_sulk|v29_stretch)\d+|sleep[01]',name):return 'front'
    if re.fullmatch(r'(?:walk|v29_carry)\d+',name):return 'side'
    if re.fullmatch(r'run\d+',name):return 'run'
    if re.fullmatch(r'(?:jump|fall)\d+',name):return 'jump'
    if re.fullmatch(r'fly\d+',name):return 'fly'
    return None

def head_cap(base,name):
    pix=base.load()
    roi=(28,82) if name=='fall2' else (0,128)
    for y in range(8,65):
        row=[x for x in range(*roi) if pix[x,y][3]>160 and max(pix[x,y][:3])<135]
        if len(row)>=4:
            top=y
            break
    else:raise ValueError('head cap missing: '+name)
    rows=[]
    for y in range(top+5,top+13):
        row=[x for x in range(*roi) if pix[x,y][3]>160 and max(pix[x,y][:3])<135]
        # The flying wing sometimes enters lower scanlines. Select the
        # contiguous segment nearest the crown in the previous scanline.
        groups=[]
        for x in row:
            if not groups or x>groups[-1][-1]+1:groups.append([x])
            else:groups[-1].append(x)
        if not groups:continue
        target=rows[-1][0] if rows else sum(row)/len(row)
        g=min(groups,key=lambda p:abs((p[0]+p[-1])/2-target)-min(len(p),32)*.12)
        rows.append(((g[0]+g[-1])/2,g[-1]-g[0]+1))
    if not rows:raise ValueError('head cap contour missing: '+name)
    cx=sum(x for x,w in rows)/len(rows)
    width=max(w for x,w in rows)+2
    return cx,top,max(24,min(43,width))

def pose_for(base,name):
    kind=family(name)
    if not kind:raise ValueError('unsupported pose '+name)
    cx,top,w=head_cap(base,name)
    n=int(re.search(r'\d+$',name).group())
    if name.startswith('walk'):data=WALK[n]
    elif name.startswith('run'):data=RUN[n]
    elif name.startswith('jump'):data=JUMP[n]
    elif name.startswith('fall'):data=FALL[n]
    elif name.startswith('fly'):data=FLY[n]
    elif name.startswith('v29_carry'):
        # This sequence is based on walking poses with small translations.
        # Track the actual cap, not the beak or the interpolated body.
        data=(cx+3.3,top+16.8,cx+12,top+15.5,cx-.8,top+33,23,0,1)
    else:
        # Eyes remain at their anatomical locations through a blink.
        # Match the cap translation and vertical stretch; don't fit eyelids.
        ey=top+18.5
        if name.startswith('v29_stretch'):ey=top+18.5+(27-top)*.08
        if name.startswith('sleep'):ey=top+18
        data=(cx+3.5,ey,cx-9.5,ey-.2,cx-.5,ey+16.5,26,0,0)
    ex,ey,fx,fy,nx,ny,nw,tilt,facing=data
    eyes=((ex,ey),(fx,fy)) if fx is not None else ((ex,ey),)
    if name=='fall2':
        cx,top,w=54,31,37
    return Pose((cx,top+w*.48),top,w,eyes,(nx,ny),nw,tilt,facing)

def canvas():return Image.new('RGBA',(SIZE*S,SIZE*S))
def coords(points):return [(round(x*S),round(y*S)) for x,y in points]
def box(x,y,w,h):return tuple(round(i*S) for i in (x,y,x+w,y+h))
def stroke(d,pts,fill,width):d.line(coords(pts),fill=fill,width=max(1,round(width*S)),joint='curve')
def place(out,im,x,y,w,h):
    im=im.resize((max(1,round(w*S)),max(1,round(h*S))),Image.Resampling.LANCZOS)
    out.alpha_composite(im,(round(x*S),round(y*S)))

def cropped(art,key):
    im=Image.open(art/(key+'.png')).convert('RGBA')
    return im.crop(im.getbbox())

def protect_beak(out,base):
    # Keep the original beak in front of neckwear / lower glasses rims.
    mask=Image.new('L',base.size,255)
    p=base.load();m=mask.load()
    for y in range(15,90):
        for x in range(128):
            r,g,b,a=p[x,y]
            if a>120 and r>130 and g>65 and g>1.6*b and r>1.05*g:m[x,y]=0
    out.putalpha(ImageChops.multiply(out.getchannel('A'),mask.resize(out.size,Image.Resampling.NEAREST)))

def rotate_about(out,angle,point):
    if not angle:return out
    return out.rotate(-angle,resample=Image.Resampling.BICUBIC,center=(point[0]*S,point[1]*S))

def glasses(p,base):
    out=canvas();d=ImageDraw.Draw(out)
    ink='#252d40';rim='#8796ad'
    ex,ey=p.eyes[0]
    # Profile lens is a real side projection, not a pair of frontal lenses
    # shifted to the beak. The far lens is narrowed and the arm runs back.
    if p.facing:
        rear=p.head[0]-p.facing*p.head_width*.34
        stroke(d,[(ex-p.facing*4.7,ey-.8),(rear,ey-.8)],ink,2)
        stroke(d,[(ex-p.facing*4.7,ey-1.3),(rear,ey-1.3)],rim,.65)
    if len(p.eyes)>1:
        fx,fy=p.eyes[1]
        stroke(d,[(ex,ey-1),(fx,fy-1)],ink,1.8)
    for i,(x,y) in enumerate(p.eyes):
        rx=5.6 if i==0 else (2.4 if p.facing else 4.6)
        ry=6.2 if i==0 else (4.6 if p.facing else 5.8)
        # No opaque tint: pupils, eyelids and original expressions stay visible.
        d.ellipse(box(x-rx,y-ry,rx*2,ry*2),fill=(90,165,205,18),outline=ink,width=round((1.0 if i and p.facing else 1.8)*S))
        d.arc(box(x-rx+.6,y-ry+.6,2*rx-1.2,2*ry-1.2),195,310,fill=rim,width=max(1,round((.5 if i and p.facing else .85)*S)))
    protect_beak(out,base)
    return out

def hat(p,key,art):
    im=cropped(art,key)
    cx,hy=p.head
    w=p.head_width*({'crown':1.04,'hat':1.16,'cap':1.22}[key])
    h=w*im.height/im.width
    # Use the bottom contact edge as the pivot. Rotate in a padded local
    # canvas before fitting; never cut off a crown against the sprite edge.
    bottom=p.top+10
    if key=='cap' and p.facing>0:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    pivot=128*S
    local=Image.new('RGBA',(256*S,256*S))
    bias=0 if key!='cap' else (p.facing or -1)*w*.12
    place(local,im,128-w/2+bias,128-h,w,h)
    local=local.rotate(-p.tilt*.45,resample=Image.Resampling.BICUBIC,center=(pivot,pivot))
    bounds=local.getbbox()
    left,top,right,low=[(v-pivot)/S for v in bounds]
    scale=min(1,(cx-1)/max(1,-left),(127-cx)/max(1,right),
              (bottom-1)/max(1,-top),(127-bottom)/max(1,low))
    out=canvas()
    place(out,local.crop(bounds),cx+left*scale,bottom+top*scale,(right-left)*scale,(low-top)*scale)
    return out

def headphones(p):
    out=canvas();d=ImageDraw.Draw(out)
    cx,cy=p.head;hw=p.head_width
    # Band follows the cap silhouette; cups sit at the ears.
    r=hw*.48;top=p.top+2;ey=cy+7
    # In a side pose the far end goes behind the skull; it must not
    # descend in front of the visible eye or beak.
    steps=range(0,26) if p.facing>0 else range(7,33) if p.facing<0 else range(33)
    pts=[(cx+r*math.cos(math.pi+i*math.pi/32),ey+(ey-top)*math.sin(math.pi+i*math.pi/32)) for i in steps]
    stroke(d,pts,'#555b68',3.6);stroke(d,pts,'#b8bdc7',2.0)
    sides=(-1,1) if not p.facing else (-p.facing,)
    for side in sides:
        x=cx+side*(r-1)
        d.rounded_rectangle(box(x-4.1,ey-4.5,8.2,12),radius=round(2.6*S),fill='#7a8290',outline='#444b58',width=S)
        d.rounded_rectangle(box(x-2.9,ey-3.5,5.8,10),radius=2*S,fill='#c0c6d0',outline='#8b93a1',width=max(1,S//2))
    return rotate_about(out,p.tilt*.20,p.head)

def neckwear(p,key,art,base):
    out=canvas();d=ImageDraw.Draw(out)
    x,y=p.neck;w=p.neck_width
    if key=='bowtie':
        y+=3
        im=cropped(art,'bowtie');im=im.crop((0,0,im.width,round(im.height*.64)))
        ww=w*.73;hh=ww*im.height/im.width
        place(out,im,x-ww/2,y-hh/2,ww,hh)
    else:
        # A short wrapped fabric band and a small draped tail, shaded from
        # the original scarf palette. No loop floating in front of the face.
        side=-p.facing if p.facing else 1
        tx=x+side*w*.21
        d.rounded_rectangle(box(tx-3,y+1,6,13),radius=2*S,fill='#a91949')
        stroke(d,[(tx-2,y+11),(tx-2,y+15)],'#d74e68',1)
        stroke(d,[(tx+1,y+11),(tx+1,y+15)],'#e2596e',1)
        points=[(x-w/2,y-3),(x-w*.24,y-1),(x,y),(x+w*.24,y-1),(x+w/2,y-3),(x+w/2,y+3),(x+w*.24,y+5),(x,y+6),(x-w*.24,y+5),(x-w/2,y+3)]
        d.polygon(coords(points),fill='#d92e56')
        stroke(d,points[:5],'#f47283',1.2)
        stroke(d,points[5:],'#a71944',1.1)
    out=rotate_about(out,p.tilt if p.facing else p.tilt*.5,p.neck)
    # The scarf / tie wrap the visible neck instead of extending into empty space.
    silhouette=base.getchannel('A').resize(out.size,Image.Resampling.NEAREST)
    out.putalpha(ImageChops.multiply(out.getchannel('A'),silhouette))
    protect_beak(out,base)
    return out

def render_layer(base,p,key,art):
    if key=='glasses':out=glasses(p,base)
    elif key in ('hat','cap','crown'):out=hat(p,key,art)
    elif key=='headphones':out=headphones(p)
    elif key in ('scarf','bowtie'):out=neckwear(p,key,art,base)
    else:raise ValueError(key)
    return out.resize((SIZE,SIZE),Image.Resampling.LANCZOS)
