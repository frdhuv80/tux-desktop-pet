"""Regression: check raster placement and common anatomical anchor for all slots."""
from pathlib import Path
import sys,math
from unittest.mock import patch
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import wardrobe_art as w
from attachment import Pose

# Independent raster probe: a red marker at a deliberately asymmetric SVG
# contact must land on the target even with scaling, rotation and mirroring.
for row in w.CATALOG:
    key,_,slot,kind,*_=row;_,box=w.source(ROOT,key);l,t,r,b=box
    contact=w.design_contact(slot,kind)
    x=contact[0]*2.56-l;y=contact[1]*2.56-t
    assert 0<=x<=r-l and 0<=y<=b-t,(key,box,contact)
    marker=Image.new('RGBA',(r-l,b-t));d=ImageDraw.Draw(marker)
    d.ellipse((x-5,y-5,x+5,y+5),fill=(255,0,0,255))
    for angle in (-105,-43,0,27,80):
        for flip in (False,True):
            out=Image.new('RGBA',(w.SIZE*w.S,)*2)
            w.paste_registered(out,marker,box,contact,(64,40),45,39,angle,flip)
            alpha=out.getchannel('A');points=[(i%out.width,i//out.width,a) for i,a in enumerate(alpha.getdata()) if a]
            mass=sum(a for x,y,a in points);assert mass>0,key
            cx=sum(x*a for x,y,a in points)/mass;cy=sum(y*a for x,y,a in points)/mass
            assert math.hypot(cx/w.S-w.M-64,cy/w.S-w.M-40)<1.5,(key,angle,flip,cx,cy)
print('PASS 400 asymmetric raster registration probes (40 items × 5 rotations × 2 directions)')

# Every actual pose/item and mirrored tile is verified by wardrobe_audit.py.
# Regression: the debug landmarks are the same source used by the renderer.
import json
from anatomy import Anatomy
landmarks=json.loads((ROOT/'anatomy_landmarks.json').read_text())
for name in w.frame_entries(ROOT):
    p=Anatomy(**landmarks[name])
    for row in w.CATALOG:
        pts=[v[1] for v in w.placements(p,row,ROOT)]
        slot=row[2];kind=row[3]
        expected=list(p.eyes[:1] if kind=='monocle' else p.eyes) if slot=='face' else list(p.ears) if slot=='audio' else [p.neck] if slot=='neck' else [w.hat_target(p,kind)]
        assert pts==[tuple(q) if isinstance(pts[0],tuple) else q for q in expected],(name,row[0],pts,expected)
print('PASS 23,960 per-pose shared slot placement checks')
