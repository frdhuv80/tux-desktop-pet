#!/usr/bin/env python3
"""Extra offline regression GIFs using the installed atlas and original sprites."""
import argparse, io, json, sys, zipfile
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from wardrobe_audit import compose
from wardrobe_art import get_frame
p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('output',type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
new=json.loads((ROOT/'wardrobe_atlas.json').read_text()); z=zipfile.ZipFile(a.baseline);old=json.loads(z.read('tux-desktop-pet/wardrobe_atlas.json'))
@lru_cache(maxsize=32)
def page(before,key,p):
    path=f'art/atlas-{key}-{p}.png';return Image.open(io.BytesIO(z.read('tux-desktop-pet/'+path)) if before else ROOT/path).convert('RGBA')
def render(n,keys,flip,before):
    pg,c,r=(old if before else new)[n];return compose(get_frame(ROOT,n),keys,{k:page(before,k,pg).crop((192*c,192*r,192*(c+1),192*(r+1))) for k in keys},flip)
def gif(name,seq,ms=120):
    frames=[]
    for n,keys,flip in seq:
        o=Image.new('RGB',(384,218),'#22252a');o.paste(render(n,keys,flip,True),(0,0));o.paste(render(n,keys,flip,False),(192,0));d=ImageDraw.Draw(o);d.text((4,195),'1.6.2 '+n,fill='white');d.text((196,195),'1.6.3 '+n,fill='white');frames.append(o)
    frames[0].save(a.output/(name+'.gif'),save_all=True,append_images=frames[1:],duration=ms,loop=0,disposal=2,optimize=False)
keys=['bowtie','thin_metal','headphones_white','crown_royal']
for flip in (False,True):gif('climb-'+('right' if flip else 'left')+'-all-slots',[(f'climb{i}',keys,flip) for i in range(8)],160)
gif('walk-climb-fall-offline-sequence',[(f'walk{i}',keys,True) for i in range(7)]+[(f'climb{i}',keys,False) for i in range(8)]+[(f'fall{i}',keys,False) for i in range(4)]+[(f'walk{i}',keys,True) for i in range(7)])
gif('sleep-wake-offline-sequence',[('idle0',keys,False)]+[(f'sleep{i}',keys,False) for i in [0,1,2,3,4,4,4,3,2,1,0]]+[('idle0',keys,False)],280)
catalog=json.loads((ROOT/'wardrobe_catalog.json').read_text());print('catalog type',type(catalog))
from wardrobe_art import CATALOG
for kind in ['idle','climb','sleep']:
    gif('headwear-'+kind,[(kind+('4' if kind=='sleep' else '0'),[row[0]],False) for row in CATALOG if row[2]=='head'],650)
z.close();print('PASS 7 extra offline asset comparisons')
