#!/usr/bin/env python3
"""Render a short README sampler from a verified public release tree.
No regenerated clothing, mock UI, new sprites, or live-session claims.
"""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("source",type=pathlib.Path)
p.add_argument("output",type=pathlib.Path)
p.add_argument("--preview",type=pathlib.Path,required=True)
a=p.parse_args()
root=a.source.resolve()
version=subprocess.check_output(["bash",str(root/"start.sh"),"--version"],text=True).strip()
tag="v"+re.search(r"\d+(?:\.\d+)+",version)[0]
mapping=json.loads((root/"wardrobe_atlas.json").read_text())
catalog={x["key"]:x for x in json.loads((root/"wardrobe_catalog.json").read_text())}
assert len(catalog)==40
assert len(mapping)==599
shell=(root/"shell.qml").read_text()
order=json.loads(re.search(r'property var outfitOrder:\s*(\[[^\n]+\])',shell)[1])
assert order==["neck","face","audio","head"]
# Execute the actual QML accessory selection logic and actual JS frame lookup,
# rather than simulating slot replacement with a separate implementation.
js=r"""
const fs=require('fs'), vm=require('vm'), assert=require('assert/strict');
const root=process.argv[1], shell=fs.readFileSync(root+'/shell.qml','utf8');
const w=vm.createContext({});
vm.runInContext(fs.readFileSync(root+'/wardrobe.js','utf8'),w);
const fn=shell.match(/function changedOutfit\(current,key\) \{[\s\S]*?\n \}/);
assert.ok(fn, 'Could not locate actual QML outfit selection function');
const q=vm.createContext({slotFor:w.slotFor});
vm.runInContext(fn[0],q);
let state={};
const choose=(k)=>state=q.changedOutfit(state,k);
const snapshots=[];
choose('cap');choose('glasses');choose('scarf');snapshots.push(state);
choose('cap_white');snapshots.push(state);
choose('baseball');choose('headphones_white');snapshots.push(state);
choose('glasses');snapshots.push(state);
choose('glasses');snapshots.push(state);
assert.deepEqual(JSON.parse(JSON.stringify(snapshots[0])),{head:'cap',face:'glasses',neck:'scarf'});
assert.deepEqual(JSON.parse(JSON.stringify(snapshots[1])),{head:'cap_white',face:'glasses',neck:'scarf'});
assert.deepEqual(JSON.parse(JSON.stringify(snapshots[2])),{head:'baseball',face:'glasses',neck:'scarf',audio:'headphones_white'});
assert.ok(!snapshots[3].face && snapshots[3].head==='baseball' && snapshots[3].neck==='scarf' && snapshots[3].audio==='headphones_white');
assert.deepEqual(JSON.parse(JSON.stringify(snapshots[2])),JSON.parse(JSON.stringify(snapshots[4])));
const names=[...Array.from({length:8},(_,i)=>'idle'+i),...Array.from({length:7},(_,i)=>'walk'+i),...Array.from({length:8},(_,i)=>'climb'+i),'sleep4'];
let tiles={};
for(const name of names)for(const item of new Set(snapshots.flatMap(s=>Object.values(s)))){
    const t=w.frameTile('frames/'+name+'.png',item);
    assert.ok(t);
    (tiles[name]??={})[item]=t;
}
console.log(JSON.stringify({snapshots,tiles}));
"""
data=json.loads(subprocess.check_output(["node","-e",js,str(root)],text=True))
outfits=data["snapshots"]
tiles=data["tiles"]
assert all(len(o)==len(set(o)) and all(catalog[k]["slot"].lower()==slot for slot,k in o.items()) for o in outfits)
print("PASS exact release QML slot replacement, toggle, independent slots and JS atlas lookup")
manifest={folder:dict((name,digest) for digest,name in (line.split("  ",1) for line in (root/(folder+".sha256")).read_text().splitlines())) for folder in ("frames","wardrobe")}
verified=set()
def verified_file(folder,name):
    path=root/folder/name
    key=(folder,name)
    if key not in verified:
        digest=manifest["frames" if folder=="frames" else "wardrobe"][name]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,path
        verified.add(key)
    return path
@lru_cache(maxsize=30)
def page(path):
    assert path.startswith("art/atlas-")
    with Image.open(verified_file("art",path.split("/")[-1])) as im:
        assert im.size==(768,384)
        return im.convert("RGBA")
def pose(name,outfit,flip=False):
    with Image.open(verified_file("frames",name+".png")) as im:
        assert im.size==(128,128)
        base=im.convert("RGBA")
    composite=Image.new("RGBA",(192,192))
    composite.alpha_composite(base,(32,32))
    for slot in order:
        if slot not in outfit:continue
        item=outfit[slot]
        t=tiles[name][item]
        pg,col,row=mapping[name]
        assert (t["source"],t["col"],t["row"])==(f"art/atlas-{item}-{pg}.png",col,row)
        layer=page(t["source"]).crop((col*192,row*192,(col+1)*192,(row+1)*192))
        composite.alpha_composite(layer)
    return composite.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else composite
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
title=ImageFont.truetype(BOLD,20)
small=ImageFont.truetype(FONT,13)
micro=ImageFont.truetype(FONT,12)
W,H=384,282
def frame(name,outfit,flip,heading,detail):
    im=Image.new("RGB",(W,H),"#20252b")
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((8,8,W-9,H-9),radius=17,fill="#252b32",outline="#49545f",width=1)
    d.text((22,20),heading,font=title,fill="#f5f4ef")
    d.text((W-22,24),tag,font=micro,fill="#f5c65c",anchor="ra")
    d.text((22,47),detail,font=small,fill="#b2b9c2")
    sprite=pose(name,outfit,flip).resize((256,256),Image.Resampling.LANCZOS)
    im.paste(sprite,((W-256)//2,36),sprite)
    d=ImageDraw.Draw(im)
    d.line((23,H-32,W-23,H-32),fill="#49545f")
    d.text((W//2,H-17),"PUBLIC SPRITES / ATLAS PREVIEW",font=micro,fill="#b2b9c2",anchor="mm")
    return im

scenes=[
    ("Black cap","Glasses + red scarf  /  idle",outfits[0],["idle"+str(i) for i in range(8)],False,150,1),
    ("White cap","Head slot replaced  /  walk",outfits[1],["walk"+str(i) for i in range(7)],False,120,2),
    ("White cap","Same outfit  /  mirrored walk",outfits[1],["walk"+str(i) for i in range(7)],True,120,1),
    ("Varsity cap","Four independent slots  /  climb",outfits[2],["climb"+str(i) for i in range(8)],False,130,1),
    ("Varsity cap","Four independent slots  /  mirrored climb",outfits[2],["climb"+str(i) for i in range(8)],True,130,1),
    ("Glasses removed","Head, neck and audio retained",outfits[3],["idle0","idle1","idle2","idle3"],False,200,1),
    ("Glasses restored","Same four-slot outfit  /  sleep",outfits[4],["sleep4"],False,900,1),
]
frames=[];durations=[];samples=[]
for heading,detail,outfit,names,flip,ms,repeat in scenes:
    for idx,name in enumerate(names*repeat):
        im=frame(name,outfit,flip,heading,detail)
        if idx==0:samples.append(im.copy())
        frames.append(im);durations.append(ms)
# One shared palette across all frames minimizes flicker and keeps download small.
sample=Image.new("RGB",(W*4,H*2),"#20252b")
for i,im in enumerate(samples):sample.paste(im,((i%4)*W,(i//4)*H))
palette=sample.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
a.output.parent.mkdir(parents=True,exist_ok=True)
indexed[0].save(a.output,save_all=True,append_images=indexed[1:],duration=durations,loop=0,optimize=True,disposal=1)
a.preview.parent.mkdir(parents=True,exist_ok=True)
# Contact sheet shows decoded GIF frames, not unquantized originals.
with Image.open(a.output) as gif:
    assert gif.is_animated and gif.size==(W,H)
    assert gif.info["loop"]==0
    actual_duration=0
    starts=[];elapsed=0
    for _,_,_,names,_,ms,repeat in scenes:
        starts.append(elapsed);elapsed+=len(names)*ms*repeat
    samples=[];next_start=0
    for i in range(gif.n_frames):
        gif.seek(i)
        ms=gif.info["duration"]
        while next_start<len(starts) and starts[next_start]<actual_duration+ms:
            samples.append(gif.convert("RGB").copy());next_start+=1
        actual_duration+=ms
    assert len(samples)==len(scenes)
    assert actual_duration==sum(durations)
    assert gif.n_frames>=40
    print(f"GIF_VERIFIED {tag} {gif.size} frames={gif.n_frames} duration_ms={actual_duration} bytes={a.output.stat().st_size}")
assert a.output.stat().st_size<1_200_000
contact=Image.new("RGB",(W*2,H*4),"#20252b")
for i,im in enumerate(samples):contact.paste(im,((i%2)*W,(i//2)*H))
contact.save(a.preview,format="JPEG",quality=83,optimize=True)
print(f"PASS verified {len(verified)} actual public sprite and atlas files by manifest; GIF SHA256={hashlib.sha256(a.output.read_bytes()).hexdigest()}")
