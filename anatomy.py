"""Offline anatomical calibration in ORIGINAL unmirrored 128×128 coordinates.

Key landmarks measured against the original drawings. White-eye components
refine open-eye positions only within a small region around the anatomical
prediction; blinking/closed/occluded eyes retain their anatomical position.
No runtime image recognition or dependency on the compositor.
"""
from dataclasses import dataclass
from functools import lru_cache
import math,re
from PIL import Image
from attachment import pose_for, family, head_cap
from extra_attachments import pose as extra_pose

@dataclass(frozen=True)
class Anatomy:
    head: tuple
    head_width: float
    seat: tuple
    eyes: tuple
    neck: tuple
    neck_width: float
    tilt: float
    facing: int
    ears: tuple
    body: tuple
    eye_sizes: tuple
    source: str

# skull center x,y; width; clockwise tilt; near then far visible eye;
# anatomical neck, not the beak; facing relative to unmirrored artwork.
MANUAL={
 'climb0':(20,28,30,0,((12,29),),(22,44),-1),
 'climb1':(40,28,34,12,((34,29),),(37,44),-1),
 'climb2':(32,29,33,9,((23,29),),(30,45),-1),
 'climb3':(26,28,31,7,((17,28),),(25,45),-1),
 'fall0':(58,35,31,0,((54,38),(44,36)),(53,53),-1),
 'fall1':(53,39,40,-7,((52,44),(38,42)),(53,61),-1),
 'fall2':(55,49,40,-48,((72,49),),(66,69),1),
 'fall3':(57,39,38,0,((55,43),(41,42)),(52,61),0),
 'sleep2':(57,46,35,0,((64,49),(48,49)),(57,64),0),
 'sleep3':(56,49,35,-14,((65,54),(49,57)),(60,69),0),
 'sleep4':(47,59,36,-38,((56,69),),(61,77),1),
 'push0':(68,57,23,7,((65,59),),(61,72),-1),
 'push1':(70,48,24,16,((66,49),),(62,63),-1),
 'push2':(72,41,24,32,((75,45),),(64,55),1),
 'push3':(89,67,34,99,((85,75),),(72,67),1),
 'push4':(86,35,39,40,((86,44),(98,48)),(75,57),1),
 'push5':(59,36,39,4,((59,40),(74,39)),(64,59),1),
 'slide0':(77,49,34,45,((72,52),(68,41)),(64,62),-1),
 'fan0':(58,35,31,0,((54,38),(44,36)),(53,53),-1),
}

def rotate(v,a):
    a=math.radians(a);c,s=math.cos(a),math.sin(a);return (c*v[0]-s*v[1],s*v[0]+c*v[1])
def offset(p,v,a):
    x,y=rotate(v,a);return (p[0]+x,p[1]+y)

def components(base):
    # Small connected white regions, not the white belly or white laser streak.
    pix=base.load();mask=set()
    for y in range(128):
        for x in range(128):
            r,g,b,a=pix[x,y]
            if a>160 and min(r,g,b)>155 and max(r,g,b)-min(r,g,b)<45:mask.add((x,y))
    out=[]
    while mask:
        stack=[mask.pop()];group=[]
        while stack:
            x,y=stack.pop();group.append((x,y))
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    q=x+dx,y+dy
                    if q in mask:mask.remove(q);stack.append(q)
        if not 4<=len(group)<=125:continue
        xs,ys=zip(*group);w=max(xs)-min(xs)+1;h=max(ys)-min(ys)+1
        if w<=16 and h<=16:
            out.append(((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,w,h,len(group)))
    return out

def refine(base,eyes,facing,closed=False):
    if closed:return eyes,tuple((10,11) if i==0 or not facing else (5,8) for i in range(len(eyes))),False
    candidates=components(base);chosen=[];sizes=[];used=set();changed=False
    for i,(x,y) in enumerate(eyes):
        far=bool(i and facing);radius=5.5 if far else 5.0
        matches=[(math.hypot(a-x,b-y),j,a,b,w,h,n) for j,(a,b,w,h,n) in enumerate(candidates) if j not in used and math.hypot(a-x,b-y)<=radius and (far or (w>=4 and h>=5 and n>=13))]
        if matches:
            _,j,a,b,w,h,n=min(matches);used.add(j)
            # The bbox of a partially visible white ring is not the pupil.
            # Keep the calibrated point on nearly closed eyes.
            if h>=5 or far:
                chosen.append((a,b));sizes.append((max(4,w+2),max(6,h+2)));changed=True;continue
        chosen.append((x,y));sizes.append((10,11) if not far else (5,8))
    if len(chosen)==2 and math.dist(*chosen)<5:return eyes,((10,11),(5,8) if facing else (10,11)),False
    return tuple(chosen),tuple(sizes),changed

def seat_from_eyes(head,width,eyes,tilt):
    # In the skull coordinate system, measure the forehead from the actual
    # visible (or calibrated closed) eyes. Not the image bbox or world origin.
    eye_line=min(rotate((x-head[0],y-head[1]),-tilt)[1] for x,y in eyes)
    depth=max(-width*.26,min(width*.12,eye_line-width*.16))
    return offset(head,(0,depth),tilt)

def calibrate(base,name):
    n=int(re.search(r'\d+$',name).group()) if re.search(r'\d+$',name) else 0;key=name
    if name.startswith('climb') and n>=4:key='climb'+str({4:2,5:1,6:0,7:1}[n])
    if name.startswith('v29_fan'):key='fall2' if 2<=n<=10 else 'fan0' if 14<=n<=22 else 'fall1'
    if name.startswith('v29_slide'):key='slide0'
    if key in MANUAL:
        x,y,w,a,eyes,neck,f=MANUAL[key];source='measured-key-pose'
        # Fan / slide frames have tiny translations and resampling in their
        # existing artwork. Use an independent visible-eye correction below.
    elif name.startswith('laugh-30-') and 3<=n<=145:
        x,y,w,a,f=extra_pose(base,name)
        eyes=(offset((x,y),(6,4),a),offset((x,y),(-7,4),a))
        neck=offset((x,y),(-2,21),a);source='laugh-key-pose+beak-tracking'
    elif name.startswith('rage'):
        # Flame pixels are not skull pixels. Original rage sprites have
        # separate eye heights; laser centers are located on the eyes.
        if n>=3:
            x,y,w,a,f=64,39,36,0,0;eyes=((72,46),(57,46));neck=(63,65)
        else:
            x,y,w,a,f=62,34,32,0,0;eyes=((67,40),(52,40));neck=(62,56)
        source='measured-rage'
    elif family(name) or name.startswith('dance-'):
        if name.startswith('dance-'):
            x,top,w=head_cap(base,name);y=top+w*.48;eyes=((x+3.5,top+18.5),(x-9.5,top+18.3));neck=(x-.5,top+35);a=f=0
        else:
            p=pose_for(base,name);x,y=p.head;w=p.head_width;eyes=p.eyes;neck=p.neck;a=p.tilt;f=p.facing
        source='frame-cap+measured-eyes'
    else:
        # Standing reactions are translated versions of the original front
        # face. Derive the cap independently from each actual frame.
        try:x,top,w=head_cap(base,name);y=top+w*.48
        except ValueError:x,y,w,a,f=extra_pose(base,name);top=y-w*.48
        eyes=((x+3.5,top+18.5),(x-9.5,top+18.3));neck=(x-.5,top+35);a=f=0
        source='frame-cap'
    closed=(name in ('blink1','blink2','idle3','idle4','idle5','idle7','sleep1','sleep2','sleep3','sleep4') or name.startswith('rage') or (name.startswith('laugh-30-') and 8<=n<=132))
    actual,sizes,found=refine(base,eyes,f,closed)
    # A translated sprite variant may have moved its head relative to its
    # measured key. Shift the skull/neck by the same small measured delta.
    if found and name.startswith(('v29_fan','v29_slide')):
        dx=sum(q[0]-p[0] for p,q in zip(eyes,actual))/len(eyes);dy=sum(q[1]-p[1] for p,q in zip(eyes,actual))/len(eyes)
        x+=dx;y+=dy;neck=(neck[0]+dx,neck[1]+dy)
    # Keep near/far eye semantics; front lenses use both true eye centers.
    # Use the upper skull line in local space, not the global bounding box.
    seat=seat_from_eyes((x,y),w,actual,a)
    ears=tuple(offset((x,y),(side*w*.46,w*.07),a) for side in ((-1,1) if f==0 else (-f,)))
    neck=offset(neck,(0,1.9),a)
    body=offset(neck,(0,w*.52),a)
    nw=max(14,min(32,w*.79))
    return Anatomy((x,y),w,seat,actual,neck,nw,a,f,ears,body,sizes,source+('+visible-eye' if found else ''))
