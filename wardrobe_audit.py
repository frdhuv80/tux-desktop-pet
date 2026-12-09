#!/usr/bin/env python3
"""Offline inspection of the actual packaged 192px atlas tiles.

This is a raster audit of application assets, NOT a Quickshell/Wayland
screenshot or GPU benchmark. --metadata-only rebuilds the developer QML
inspection index after wardrobe_art.py. The default also creates contact
sheets, landmark sheets, combination sheets and optional before/after GIFs.
"""
import argparse, collections, csv, hashlib, io, json, math, re, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
import wardrobe_art as w
from anatomy import Anatomy
ROOT=Path(__file__).resolve().parent
ORDER=('neck','face','audio','head')
COLORS={'head':'#ffe268','face':'#64eaff','neck':'#ff82bc','audio':'#9babff','body':'#9cef8b'}
COMBOS={
 'king':{'head':'crown','face':'glasses','neck':'scarf'},
 'cap-studio':{'head':'cap','face':'round','audio':'headphones_studio'},
 'formal':{'head':'hat','face':'monocle','neck':'tie'},
 'hood-audio':{'head':'hood','face':'aviators','audio':'headset_game'},
 'all-slots':{'head':'crown_royal','face':'thin_metal','neck':'bowtie','audio':'headphones_white'},
}

def family_name(n):return re.sub(r'\d+$','',n).rstrip('-')
def frame_index(n):m=re.search(r'\d+$',n);return int(m.group()) if m else 0

def bbox(im):return im.getchannel('A').point(lambda x:255 if x>=32 else 0).getbbox()
def background(base):
    o=Image.new('RGBA',(192,192),'#4b5058');o.alpha_composite(base,(32,32));return o

def compose(base,keys,layers,mirror=False):
    o=background(base)
    for key in keys:
        if key:o.alpha_composite(layers[key])
    return o.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if mirror else o

def marks(im,p,info=None):
    d=ImageDraw.Draw(im)
    def xy(v):return (v[0]+32,v[1]+32)
    def pt(v,color):
        x,y=xy(v);d.line((x-3,y,x+3,y),fill=color);d.line((x,y-3,x,y+3),fill=color)
    def line(v,width,color):
        a=math.radians(p.tilt);dx=math.cos(a)*width/2;dy=math.sin(a)*width/2
        d.line((xy((v[0]-dx,v[1]-dy)),xy((v[0]+dx,v[1]+dy))),fill=color,width=1)
    pt(p.head,COLORS['head']);pt(p.seat,COLORS['head']);line(p.seat,p.head_width,COLORS['head']);line(p.neck,p.neck_width,COLORS['neck']);pt(p.neck,COLORS['neck']);pt(p.body,COLORS['body'])
    for q in p.eyes:pt(q,COLORS['face'])
    for q in p.ears:pt(q,COLORS['audio'])
    if info:
        for slot,(b,targets) in info.items():
            d.rectangle((b[0]+32,b[1]+32,b[2]+32,b[3]+32),outline=COLORS[slot]);
            for q in targets:pt(q,COLORS[slot])
    return im

def make_sheet(entries,path,cols=16,cell=192):
    label=16;rows=(len(entries)+cols-1)//cols
    out=Image.new('RGB',(cols*cell,rows*(cell+label)), '#22252a');d=ImageDraw.Draw(out)
    for i,(name,im) in enumerate(entries):
        x=i%cols*cell;y=i//cols*(cell+label);out.paste(im.convert('RGB'),(x,y));d.text((x+3,y+cell+1),name,fill='#eeeeee')
    out.save(path,quality=88,subsampling=0,optimize=True) if path.suffix=='.jpg' else out.save(path)

def registration(p,row,box):
    slot=row[2];targets=[]
    for contact,target,width,height,angle,flip in w.placements(p,row,ROOT):
        assert all(math.isfinite(x) for x in (*contact,*target,width,height,angle))
        assert 2<=width<=110 and 2<=height<=100,(row[0],width,height)
        assert -2<=target[0]<=130 and -2<=target[1]<=130,(row[0],target)
        # Independently undo the transformed image-center offset to recover
        # the contact coordinate; cropped transparent pixels cannot move it.
        cx,cy=w.registered_center(box,contact,target,width,height,angle,flip)
        l,t,r,b=box;fx=(contact[0]*2.56-l)/(r-l);fy=(contact[1]*2.56-t)/(b-t)
        assert 0<=fx<=1 and 0<=fy<=1,(row[0],contact,box)
        if flip:fx=1-fx
        a=math.radians(angle);dx=(fx-.5)*width;dy=(fy-.5)*height
        recovered=(cx+math.cos(a)*dx-math.sin(a)*dy,cy+math.sin(a)*dx+math.cos(a)*dy)
        assert math.dist(recovered,target)<1e-8
        targets.append([round(q,3) for q in target])
    expected=list(p.eyes[:1] if row[3]=='monocle' else p.eyes) if slot=='face' else list(p.ears) if slot=='audio' else [p.neck] if slot=='neck' else [w.hat_target(p,row[3])]
    assert len(expected)==len(targets) and all(math.dist(a,b)<.002 for a,b in zip(expected,targets)),(row[0],expected,targets)
    return targets

def audit(out,metadata_only=False,baseline=None):
    names=w.frame_entries(ROOT);mapping=json.loads((ROOT/'wardrobe_atlas.json').read_text());poses=json.loads((ROOT/'anatomy_landmarks.json').read_text());assert set(names)==set(mapping)==set(poses)
    groups=collections.defaultdict(list)
    for n in names:groups[family_name(n)].append(n)
    for seq in groups.values():seq.sort(key=frame_index)
    names=[n for seq in groups.values() for n in seq]
    bases={n:w.get_frame(ROOT,n) for n in names};pmap={n:Anatomy(**poses[n]) for n in names}
    digestgroups=collections.defaultdict(list)
    for n in names:
        p=pmap[n];assert 10<p.head_width<50 and p.facing in (-1,0,1)
        for v in (p.head,p.seat,p.neck,*p.eyes,*p.ears):assert all(math.isfinite(x) and -2<=x<=130 for x in v),(n,v)
        digestgroups[hashlib.sha256(bases[n].tobytes()).hexdigest()].append(n)
    for seq in digestgroups.values():assert all(poses[n]==poses[seq[0]] for n in seq),seq
    pages=collections.defaultdict(list)
    for n in names:
        page,col,row=mapping[n];pages[page].append((n,col,row))
    meta={n:{} for n in names};combo_layers={n:{} for n in names};selected={k for c in COMBOS.values() for k in c.values()};sample_rows=[];count=0;directions=0;equivalence=0
    if not metadata_only:
        out.mkdir(parents=True,exist_ok=True);(out/'items').mkdir(exist_ok=True);(out/'landmarks').mkdir(exist_ok=True)
    for i,row in enumerate(w.CATALOG):
        key,_,slot,*_=row;_,box=w.source(ROOT,key);tiles={};digests={}
        for page,entries in pages.items():
            with Image.open(ROOT/'art'/f'atlas-{key}-{page}.png') as sheet:
                assert sheet.mode=='RGBA' and sheet.size==(768,384),(key,page)
                for n,col,r in entries:
                    im=sheet.crop((col*192,r*192,(col+1)*192,(r+1)*192));b=bbox(im)
                    assert b and min(b[:2])>0 and max(b[2:])<192,(key,n,b)
                    targets=registration(pmap[n],row,box)
                    # The source pose is fixed at (32,32) for every item.
                    # Verify reflected tile geometry and pixel restoration.
                    flip=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT);fb=bbox(flip)
                    assert fb==(192-b[2],b[1],192-b[0],b[3]),(key,n,b,fb)
                    assert flip.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()==im.tobytes()
                    # Local contact may be transparent (hood opening, chain
                    # interior), but it must be in the rendered neighborhood.
                    for x,y in targets:
                        x+=32;y+=32
                        assert b[0]-8<=x<=b[2]+8 and b[1]-8<=y<=b[3]+8,(key,n,b,x,y)
                    meta[n][key]=[[v-32 for v in b],targets]
                    digests[n]=hashlib.sha256(im.tobytes()).digest();count+=1;directions+=2
                    if not metadata_only:
                        tiles[n]=compose(bases[n],[key],{key:im})
                        if key in selected:combo_layers[n][key]=im
        for seq in digestgroups.values():
            assert all(digests[n]==digests[seq[0]] for n in seq),(key,seq)
            equivalence+=len(seq)-1
        if not metadata_only:
            for j in range(0,len(names),300):
                make_sheet([(n,tiles[n]) for n in names[j:j+300]],out/'items'/f'{key}-{j//300+1}.jpg')
            sample_rows.append((key,tiles['idle0']))
        print(f'{i+1:02}/{len(w.CATALOG)} {key}: {len(names)} source tiles / {len(names)*2} directions',flush=True)
    (ROOT/'anatomy_debug.js').write_text('// Generated by wardrobe_audit.py; debug window only.\nvar groups = '+json.dumps(groups,separators=(',',':'))+'\nvar frames = '+json.dumps(poses,separators=(',',':'))+'\nvar layers = '+json.dumps(meta,separators=(',',':'))+'\n')
    print(f'PASS {count} tiles, {directions} directional checks, {equivalence} identical-pixel cross-state comparisons',flush=True)
    if metadata_only:return
    make_sheet(sample_rows,out/'all-40-idle.png',cols=8)
    # All 599 poses with landmarks, split into manageable contact sheets.
    for j in range(0,len(names),150):make_sheet([(n,marks(background(bases[n]),pmap[n])) for n in names[j:j+150]],out/'landmarks'/f'landmarks-{j//150+1}.jpg',cols=12)
    combos=0
    for label,outfit in COMBOS.items():
        keys=[outfit[s] for s in ORDER if s in outfit];assert len({w.CATALOG[w.KEYS.index(k)][2] for k in keys})==len(keys)
        samples=[]
        for n in names:
            layers=combo_layers[n];a=compose(bases[n],keys,layers);b=compose(bases[n],keys,layers,True)
            assert a.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()==b.tobytes()
            # Removing/replacing a slot builds a fresh composition; compare
            # the result to the same ordered layer list without that slot.
            for key in keys:
                remaining=[k for k in keys if k!=key];fresh=compose(bases[n],remaining,layers)
                assert compose(bases[n],[outfit[s] for s in ORDER if s in outfit and outfit[s]!=key],layers).tobytes()==fresh.tobytes()
            combos+=2
            if n==groups[family_name(n)][0] or frame_index(n)%24==0:
                samples.extend(((n+' L',a),(n+' R',b)))
        make_sheet(samples,out/f'combo-{label}.jpg',cols=12)
    print(f'PASS {combos} combination/direction composites across all {len(names)} frames',flush=True)
    # Large pose changes may come from the original art. Log them rather
    # than pretending a source animation can be made continuous by offsets.
    with (out/'motion-review.csv').open('w') as f:
        wr=csv.writer(f);wr.writerow(['family','frame_a','frame_b','head_delta_px','seat_delta_px','eye_delta_px','eye_relative_delta_px','width_delta_px','angle_delta_deg'])
        for g,seq in groups.items():
            for a,b in zip(seq,seq[1:]):
                pa,pb=pmap[a],pmap[b];hd=math.dist(pa.head,pb.head);sd=math.dist(pa.seat,pb.seat);ed=math.dist(pa.eyes[0],pb.eyes[0]);rel=math.dist((pa.eyes[0][0]-pa.head[0],pa.eyes[0][1]-pa.head[1]),(pb.eyes[0][0]-pb.head[0],pb.eyes[0][1]-pb.head[1]));wd=abs(pa.head_width-pb.head_width);ad=abs((pa.tilt-pb.tilt+180)%360-180)
                if max(hd,sd,ed)>5 or rel>3 or wd>3 or ad>15:wr.writerow([g,a,b,*[round(v,2) for v in (hd,sd,ed,rel,wd,ad)]])
    if baseline:comparisons(out,baseline,groups,bases,combo_layers,mapping)
    (out/'summary.json').write_text(json.dumps(dict(items=len(w.CATALOG),frames=len(names),families=len(groups),unique_pixel_frames=len(digestgroups),tiles=count,directions=directions,identical_pixel_comparisons=equivalence,combination_direction_composites=combos,rendering='actual asset raster composites; not live Quickshell'),indent=2)+'\n')
    print('PASS report and contact sheets',flush=True)

def comparisons(out,baseline,groups,bases,combo_layers,mapping):
    target=out/'comparisons';target.mkdir(exist_ok=True)
    with zipfile.ZipFile(baseline) as z:
        old=json.loads(z.read('tux-desktop-pet/wardrobe_atlas.json'))
        from functools import lru_cache
        @lru_cache(maxsize=24)
        def oldsheet(key,page):return Image.open(io.BytesIO(z.read(f'tux-desktop-pet/art/atlas-{key}-{page}.png'))).convert('RGBA')
        for group,label,fps in [('idle','king',3),('walk','cap-studio',9),('dance','king',24),('jump','formal',10),('fall','king',9),('push','cap-studio',10),('fly','hood-audio',9),('sleep','formal',2),('work','all-slots',24),('laugh-30','formal',30),('victory-30','king',30),('rage','hood-audio',9),('v29_fan','king',12),('v29_slide','cap-studio',12),('climb','cap-studio',5)]:
            seq=groups[group];keys=[COMBOS[label][s] for s in ORDER if s in COMBOS[label]];frames=[]
            for n in seq:
                pg,c,r=old[n];prev={k:oldsheet(k,pg).crop((c*192,r*192,(c+1)*192,(r+1)*192)) for k in keys}
                a=compose(bases[n],keys,prev);b=compose(bases[n],keys,combo_layers[n]);canvas=Image.new('RGB',(384,218),'#22252a');canvas.paste(a,(0,0));canvas.paste(b,(192,0));d=ImageDraw.Draw(canvas);d.text((5,195),'1.6.2  '+n,fill='white');d.text((197,195),'1.6.3  '+n,fill='white');frames.append(canvas)
            frames[0].save(target/f'{group}.gif',save_all=True,append_images=frames[1:],duration=round(1000/fps),loop=0,disposal=2,optimize=False)
    print('PASS 15 before/after GIFs (original frame order, no interpolation)',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=ROOT/'wardrobe-audit');p.add_argument('--metadata-only',action='store_true');p.add_argument('--baseline',type=Path);a=p.parse_args();audit(a.output,a.metadata_only,a.baseline)
