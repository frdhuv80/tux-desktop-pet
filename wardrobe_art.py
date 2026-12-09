"""Offline, pose-fitted wardrobe asset builder. New original SVG artwork.
Pillow and CairoSVG are build-only dependencies; ready-to-use PNGs are shipped.
Original 128px Tux drawings and reaction sheets remain untouched.
"""
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageChops
import math, json, hashlib, io, os, re
from attachment import pose_for, family, head_cap, Pose
from anatomy import calibrate, offset, Anatomy
from extra_attachments import pose as extra_pose, extra_names, reaction_names, REACTIONS
ROOT=Path(__file__).resolve().parent
M=32; SIZE=192; S=2
# id, label, slot, drawing, relative width, dark, mid, highlight
CATALOG=[
('crown','Gold crown','head','crown',1.35,'#986010','#efc75a','#fff2ba'),
('crown_silver','Silver crown','head','crown',1.35,'#526171','#aebfce','#f6fbff'),
('crown_royal','Royal jeweled crown','head','royal',1.42,'#9c5e16','#eec65d','#fff0a9'),
('cap','Black cap','head','cap',1.40,'#111821','#454b55','#9198a4'),
('cap_white','White cap','head','cap',1.40,'#919ba8','#e5e6e2','#ffffff'),
('baseball','Varsity baseball cap','head','baseball',1.42,'#1b345b','#567bab','#d6e5f2'),
('winter','Winter trapper hat','head','trapper',1.34,'#654126','#b68a57','#e7d0ab'),
('beanie','Ribbed beanie','head','beanie',1.20,'#26374a','#5c7f99','#a9c9d9'),
('pom','Pom-pom hat','head','pom',1.22,'#7d353b','#d17163','#f8c6b3'),
('hat','Black top hat','head','top',1.36,'#181a20','#404653','#9fa5af'),
('cowboy','Cowboy hat','head','cowboy',1.62,'#704122','#b37c42','#e6c99d'),
('beret','Wool beret','head','beret',1.29,'#67242e','#b84b57','#eca2a1'),
('panama','Straw Panama','head','panama',1.58,'#977b41','#dcc283','#fff1cd'),
('hood','Hood','head','hood',1.40,'#18222d','#4a5766','#a0abb7'),
('santa','Santa hat','head','santa',1.44,'#8c1726','#df3940','#ff978b'),
('wizard','Wizard hat','head','wizard',1.50,'#29234c','#725ba8','#bbace5'),
('fedora','Felt fedora','head','fedora',1.50,'#4b3b30','#8a7561','#cfbaa2'),
('bucket','Bucket hat','head','bucket',1.50,'#263d34','#6b856e','#bccbb5'),
('glasses','Classic clear glasses','face','classic',1,'#19212b','#718196','#cfdeea'),
('round','Round glasses','face','round',1,'#644321','#af8550','#ffe8b4'),
('sunglasses','Black sunglasses','face','sun',1,'#111821','#47525f','#c4d0d8'),
('aviators','Aviators','face','aviator',1,'#725324','#ba9e5e','#fff2c1'),
('thin_metal','Thin metal glasses','face','thin',1,'#626d79','#bac8d4','#fff'),
('rectangle','Rectangular glasses','face','rectangle',1,'#202631','#71829a','#dce6ef'),
('monocle','Monocle','face','monocle',1,'#765020','#cfa753','#fff1b0'),
('gaming','Gaming glasses','face','gaming',1,'#372b36','#b27536','#ffe1a0'),
('scarf','Red scarf','neck','scarf',1,'#821629','#ce3e50','#efa2a7'),
('scarf_black','Black scarf','neck','scarf',1,'#18212a','#4e5762','#a5acb5'),
('scarf_knit','Knitted winter scarf','neck','knit',1.05,'#2e475a','#5991a7','#bddce0'),
('scarf_plaid','Plaid scarf','neck','plaid',1.05,'#69372e','#a96848','#e8bf94'),
('tie','Business tie','neck','tie',.56,'#192f4d','#5575a1','#a0b8d9'),
('tie_red','Red silk tie','neck','tie',.56,'#761a2a','#c54155','#ffbac1'),
('bowtie_black','Black bow tie','neck','bow',.85,'#151c24','#414b56','#9aa2aa'),
('bowtie','Red bow tie','neck','bow',.85,'#761b2b','#c63c50','#f9b2bc'),
('chain','Gold chain','neck','chain',1,'#87591d','#d8a83d','#fff0a3'),
('headphones','Black over-ear headphones','audio','closed',1,'#171c22','#58616b','#aab5c1'),
('headphones_white','White wireless headphones','audio','wireless',1,'#8995a1','#dce2e5','#fff'),
('headset_game','Gaming headset','audio','gaming',1,'#272333','#5c4d75','#bfa2f0'),
('headset_mic','Headset with microphone','audio','mic',1,'#21303c','#576a7b','#b4cbd9'),
('headphones_studio','Studio headphones','audio','studio',1,'#392f28','#84705c','#d2bca2')]
KEYS=tuple(x[0] for x in CATALOG)
# Contact coordinates in original 100x100 SVG, independent of alpha bounds.
# Local seat and its actual contact span in 100×100 source artwork.
# Brim, visor, earflaps and pompom are NOT used to compute the head width.
HEAD_CONTACT = {
 'crown':(50,85,66), 'royal':(50,85,74), 'cap':(60,75,64),
 'baseball':(60,75,64), 'trapper':(50,79,72), 'beanie':(50,79,72),
 'pom':(50,79,72), 'top':(50,77,52), 'cowboy':(50,73,50),
 'beret':(50,76,65), 'panama':(50,73,48), 'hood':(50,34,72),
 'santa':(47,82,70), 'wizard':(50,80,49), 'fedora':(50,73,48),
 'bucket':(50,83,68),
}
NECK_CONTACT = {'scarf':(50,40), 'knit':(50,40), 'plaid':(50,40),
                'tie':(50,26), 'bow':(50,49), 'chain':(50,40)}

def design_contact(slot,kind):
    if slot=='head':return HEAD_CONTACT[kind][:2]
    if slot=='neck':return NECK_CONTACT[kind]
    # Aviator lens shape is not vertically centered in the SVG viewport.
    if slot=='face' and kind=='aviator':return (50,53)
    return (50,50)

def head_seat(p):
    return p.seat if isinstance(p,Anatomy) else (p.head[0],p.top+p.head_width*.37)

# Clearance from upper eye line in local head coordinates, not world Y.
# Wide brims need room for the portion below their attachment seam.
HEAD_CLEARANCE = {'crown':.055,'royal':.065,'cap':.025,'baseball':.025,
                  'trapper':.02,'beanie':.025,'pom':.025,'top':.105,
                  'cowboy':.13,'beret':.01,'panama':.11,'hood':0,
                  'santa':.035,'wizard':.10,'fedora':.105,'bucket':.055}

def hat_target(p,kind):
    if kind=='hood':return offset(p.head,(0,-p.head_width*.18),p.tilt)
    return offset(head_seat(p),(0,p.head_width*(.055-HEAD_CLEARANCE[kind])),p.tilt)


def P(d,f='url(#cloth)',c='',w=1):
    return f'<path d="{d}" fill="{f}"'+(f' stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if c else '')+'/>'
def L(d,c='#fff',w=1.3,opacity=.5):return f'<g opacity="{opacity}">'+P(d,'none',c,w)+'</g>'
def E(x,y,rx,ry,f,c='',w=1):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{c or "none"}" stroke-width="{w}"/>'
def svg(body,d,m,h):
    def grad(k,stops):return f'<linearGradient id="{k}" x1="0%" y1="0%" x2="25%" y2="100%">'+''.join(f'<stop offset="{n}%" stop-color="{c}"/>' for n,c in stops)+'</linearGradient>'
    defs=grad('cloth',[(0,m),(16,h),(37,m),(85,d),(100,d)])+grad('metal',[(0,h),(20,m),(42,d),(53,h),(76,m),(100,d)])+grad('black',[(0,'#59616b'),(38,'#2b3037'),(100,'#0b0e13')])+grad('fur',[(0,'#fffdf4'),(58,'#dfddd3'),(100,'#a1a3a0')])+grad('gem',[(0,'#ffd9ed'),(32,'#da476e'),(100,'#651332')])+grad('smoke',[(0,'#687a8b'),(36,'#283744'),(100,'#11191e')])+'''<linearGradient id="lens" x2="25%" y2="100%"><stop stop-color="#bddfea" stop-opacity=".24"/><stop offset="1" stop-color="#498fb0" stop-opacity=".06"/></linearGradient><linearGradient id="amber" x2="25%" y2="100%"><stop stop-color="#fff2b0" stop-opacity=".40"/><stop offset="1" stop-color="#df9b32" stop-opacity=".19"/></linearGradient>'''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100"><defs>{defs}</defs>{body}</svg>'

def head(k,d,m,h):
    if k=='crown':
        o=P('M8 30 L29 48 50 12 71 48 92 30 83 81 Q50 92 17 81Z','url(#metal)',d,2)+P('M16 68 Q50 76 84 68 L82 81 Q50 91 18 81Z','url(#metal)',d,1.5)+L('M16 39 L29 53 50 17 71 53 84 39 M20 71 Q50 79 80 71',h,2,.9)
        for x,y in [(8,30),(50,12),(92,30)]:o+=E(x,y,4.8,4.8,'url(#metal)',d,1)
        for x,y in [(29,62),(50,57),(71,62)]:o+=P(f'M{x} {y-6} l5 6 -5 6 -5 -6Z','url(#gem)',h,1.2)
        return o
    if k=='royal':
        o=P('M17 67 Q8 21 32 19 Q50 1 68 19 Q92 21 83 67Z','#861d3d',d,2)+P('M17 65 Q6 17 30 23 Q52 37 50 66 L43 65 Q44 38 28 30 Q15 31 24 65Z','url(#metal)',d)+P('M83 65 Q94 17 70 23 Q48 37 50 66 L57 65 Q56 38 72 30 Q85 31 76 65Z','url(#metal)',d)+P('M45 66 L47 11 H53 L55 66Z','url(#metal)',d)+P('M44 13 H56 V8 H52 V3 H48 V8 H44Z','url(#metal)',d)+P('M9 61 Q50 70 91 61 L87 81 Q50 93 13 81Z','url(#metal)',d,2)+P('M12 67 Q50 75 88 67 L87 77 Q50 85 13 77Z','#63223c')
        for x in (23,36,50,64,77):o+=E(x,75,4.3,4.3,'url(#gem)',h,1.6)
        return o+L('M16 63 Q50 71 84 63',h,2,.9)
    if k in ('cap','baseball'):
        o=P('M19 65 Q13 40 33 23 Q55 9 76 23 Q95 33 95 68 Q91 82 69 77 L31 75Z','url(#cloth)',d,2)+P('M19 66 Q33 54 50 61 Q68 66 73 78 Q48 77 32 84 Q13 94 7 87 Q1 82 10 76Z','url(#cloth)',d,1.6)+L('M50 20 Q73 36 74 65',h,1.6,.65)+L('M49 20 Q30 36 29 58',d,1.7,.8)+L('M11 82 Q29 70 48 71',h,1.8,.6)+E(56,17,4,2.5,m)
        return o+(P('M32 39 L43 36 51 43 48 54 36 56 29 48Z','#eae5d7',d,1.5)+P('M34 43 H46 V46 H42 V53 H38 V46 H34Z',d) if k=='baseball' else '')
    if k in ('beanie','pom','trapper'):
        o=P('M17 65 Q10 38 25 23 Q34 10 50 10 Q70 10 82 26 Q92 41 83 67Z','url(#cloth)',d,2)
        for x in range(25,83,8):o+=L(f'M{x} 60 Q{50+(x-50)*.65} 28 50 13',h,1.6,.5)+L(f'M{x+2} 62 Q{50+(x-48)*.65} 29 51 13',d,1,.6)
        o+=P('M14 58 Q50 64 86 58 L86 76 Q50 84 14 76Z','url(#cloth)',d,2)
        for x in range(19,86,5):o+=L(f'M{x} 63 l0 13',h,1.5,.5)
        if k=='pom':o+=P('M42 14 Q33 9 38 3 Q39 0 45 2 Q50 0 55 2 Q63 0 64 5 Q72 8 63 15 Q53 19 42 14Z','url(#fur)',d,1)
        if k=='trapper':o+=P('M13 48 Q9 60 14 80 L25 93 Q32 94 34 85 L31 57Z','url(#fur)',d,2)+P('M87 48 Q91 60 86 80 L75 93 Q68 94 66 85 L69 57Z','url(#fur)',d,2)+P('M24 38 Q50 29 76 38 L77 62 Q50 73 23 62Z','url(#fur)',d,1.5)+L('M29 42 Q50 35 71 42','#fff',2,.75)
        return o
    if k=='top':return P('M24 12 Q50 3 76 12 L73 68 Q98 72 96 83 Q88 94 50 91 Q12 94 4 83 Q2 72 27 68Z','url(#black)',d,2)+P('M24 12 Q50 20 76 12 L73 69 Q50 80 27 69Z','url(#cloth)',d,1.8)+E(50,12,26,6,'url(#black)',m,1.3)+P('M27 58 Q50 69 73 58 L73 69 Q50 79 27 69Z','#792a3b',d,1.5)+L('M28 59 Q50 68 72 59 M10 81 Q50 95 90 81',h,1.4,.65)
    if k in ('cowboy','panama','fedora','bucket'):
        brim,crown={'cowboy':('M5 56 Q7 85 38 86 Q50 90 62 86 Q93 85 95 56 Q80 73 72 66 L28 66 Q20 73 5 56Z','M27 65 L30 25 Q36 13 48 24 Q50 26 52 24 Q64 13 70 25 L73 65 Q50 77 27 65Z'),'bucket':('M23 48 Q13 58 5 77 Q50 96 95 77 Q87 58 77 48Z','M23 48 L28 20 Q50 12 72 20 L77 48 Q50 62 23 48Z'),'panama':('M4 72 Q5 58 31 57 H69 Q95 58 96 72 Q90 85 50 88 Q10 85 4 72Z','M27 62 L30 27 Q37 17 50 22 Q63 17 70 27 L73 62 Q50 74 27 62Z'),'fedora':('M7 70 Q15 57 32 55 L68 55 Q91 58 94 70 Q88 81 50 85 Q12 83 7 70Z','M27 62 L30 29 Q36 13 50 25 Q64 13 70 29 L73 62 Q50 74 27 62Z')}[k]
        o=P(brim,'url(#cloth)',d,2)+P(crown,'url(#cloth)',d,2)+L('M33 29 Q50 37 67 29 M10 73 Q50 90 90 73',h,1.6,.6)
        if k!='bucket':o+=P('M28 52 Q50 61 72 52 L73 62 Q50 74 27 62Z','url(#black)',d,1.2)
        else:o+=L('M14 71 Q50 87 86 71',d,1.6,.8)+L('M18 65 Q50 78 82 65',h,1.4,.7)
        if k=='cowboy':o+=P('M45 58 H55 V64 H45Z','url(#metal)',d,1)
        if k=='panama':
            for y in range(27,53,5):o+=L(f'M32 {y} Q50 {y+5} 68 {y}',d,.9,.45)
        return o
    if k=='beret':return P('M10 50 Q8 23 35 16 Q63 7 84 28 Q99 42 86 59 L73 72 Q51 79 26 70Z','url(#cloth)',d,2)+P('M25 62 Q50 70 76 61 L73 73 Q50 81 26 73Z','url(#cloth)',d,1.4)+P('M48 18 Q45 8 51 7 L55 9 L53 18Z',d)+L('M17 43 Q25 24 50 23',h,2,.6)
    if k=='hood':return P('M8 90 Q1 60 12 29 Q25 4 50 5 Q75 4 88 29 Q99 60 92 90 L77 85 Q89 58 76 34 Q64 15 50 15 Q36 15 24 34 Q11 58 23 85Z','url(#cloth)',d,2)+L('M12 85 Q4 49 20 26 Q31 9 50 9 Q69 9 80 26 Q96 49 88 85',h,2,.6)+L('M24 84 L29 75 M76 84 L71 75',h,2,.8)
    if k=='santa':return P('M14 70 Q14 43 34 19 Q50 1 71 15 Q83 20 89 43 L90 58 Q81 52 74 44 Q73 62 78 71Z','url(#cloth)',d,2)+L('M19 65 Q26 35 46 21 Q60 12 73 22',h,2,.6)+P('M12 65 Q50 72 82 65 L83 81 Q48 90 12 81Z','url(#fur)','#777c80',1.5)+E(91,58,8.5,8.5,'url(#fur)','#92938b',1.2)+L('M15 69 Q50 77 79 69','#fff',2,.85)
    if k=='wizard':
        o=P('M12 75 Q16 67 29 65 Q38 31 62 5 Q70 2 68 13 Q61 40 73 65 Q93 69 96 79 Q84 90 50 90 Q16 90 4 80Z','url(#cloth)',d,2)+P('M29 65 Q50 75 73 65 L77 72 Q50 83 23 72Z','url(#metal)',d,1.4)+L('M36 60 Q46 26 62 11',h,2,.65)
        for x,y,s in [(51,31,6),(44,51,4),(63,58,4)]:o+=P(f'M{x} {y-s} l{s*.25} {s*.75} {s*.75} {s*.25} {-s*.75} {s*.25} {-s*.25} {s*.75} {-s*.25} {-s*.75} {-s*.75} {-s*.25} {s*.75} {-s*.25}Z','#f3d49a')
        return o
    raise ValueError(k)

def face(k,d,m,h):
    shapes={'round':'M12 50 A38 38 0 1 0 88 50 A38 38 0 1 0 12 50Z','monocle':'M12 50 A38 38 0 1 0 88 50 A38 38 0 1 0 12 50Z','aviator':'M10 22 Q51 9 90 22 L87 46 Q77 85 52 89 Q18 90 11 52Z','rectangle':'M9 27 Q12 20 21 20 H79 Q91 20 91 29 V71 Q91 80 79 80 H21 Q9 80 9 71Z','gaming':'M7 30 L17 19 H83 L93 30 86 68 70 81 H30 L14 68Z'}
    shape=shapes.get(k,'M9 31 Q9 16 27 17 H73 Q91 16 91 31 L88 65 Q85 83 66 85 H34 Q15 83 12 65Z');fill='url(#smoke)' if k in ('sun','aviator') else 'url(#amber)' if k=='gaming' else 'url(#lens)';w=4 if k in ('thin','aviator','monocle') else 7 if k in ('classic','round') else 9
    return P(shape,fill,d,w+2)+P(shape,'none','url(#metal)',w)+L('M20 36 Q22 25 38 25',h,2.2,.66)+L('M64 73 L77 63',h,1.5,.25)

def neck(k,d,m,h):
    if k in ('scarf','knit','plaid'):
        o=P('M53 30 Q69 27 78 45 L81 87 L68 83 61 90 54 55Z','url(#cloth)',d,1.8)+P('M5 18 Q50 36 95 18 L94 43 Q50 62 6 43Z','url(#cloth)',d,2)+P('M49 29 Q63 23 72 33 L71 51 Q60 56 49 49Z','url(#cloth)',d,1.4)+L('M9 22 Q50 39 91 22',h,1.5,.64)+L('M8 40 Q50 56 92 40',d,1.5,.85)+L('M61 56 L66 80',h,2,.4)
        for x in (58,64,70,76):o+=L(f'M{x} 81 l1 8',h,2,.85)
        if k=='knit':
            for x in range(12,93,8):o+=L(f'M{x} {23+int(11*(1-abs(x-50)/45))} l1 12',h,2,.5)
        if k=='plaid':
            for x in (24,41,58,75):o+=L(f'M{x} 30 l0 18','#e7c39a',3,.7)
            o+=L('M8 32 Q50 48 92 32 M58 65 L79 70','#e4bd8c',3,.8)
        return o
    if k=='tie':
        o=P('M26 9 L50 19 74 9 66 29 50 35 34 29Z','url(#cloth)',d,2)+P('M43 29 H57 L68 76 50 92 32 76Z','url(#cloth)',d,2)
        for y in (41,53,65):o+=L(f'M40 {y+7} L59 {y}',h,2,.5)
        return o+L('M45 34 L42 74',h,1.7,.6)
    if k=='bow':return P('M48 36 Q27 19 10 22 Q3 39 7 67 Q27 73 48 58 Q73 73 93 67 Q97 39 90 22 Q73 19 52 36Z','url(#cloth)',d,2)+P('M44 37 Q50 33 56 37 L56 60 Q50 65 44 60Z','url(#cloth)',d,2)+L('M12 29 Q27 31 42 43 M12 63 Q26 58 42 51 M88 29 Q73 31 58 43 M88 63 Q74 58 58 51',h,2,.55)
    if k=='chain':
        o=''
        for i in range(13):
            t=i/12;x=8+84*t;y=28+38*math.sin(t*math.pi);a=math.degrees(math.atan2(38*math.pi*math.cos(t*math.pi),84));o+=f'<g transform="rotate({a} {x} {y})">'+E(x,y,5.7,4,'none','url(#metal)',3.7)+'</g>'
        return o+P('M46 67 L54 67 57 79 50 86 43 79Z','url(#metal)',d,1.2)
    raise ValueError(k)

def audio(k,d,m,h):
    o=P('M21 14 Q50 5 79 14 Q91 28 90 50 Q90 76 79 88 Q50 95 21 88 Q9 76 10 50 Q9 28 21 14Z','url(#black)',d,2.2)+P('M28 19 Q50 13 72 19 Q80 32 80 50 Q80 70 72 82 Q50 87 28 82 Q20 70 20 50 Q20 32 28 19Z','url(#cloth)',d,2)+L('M29 23 Q50 17 70 23 M24 34 Q20 51 24 65',h,2,.8)
    if k=='wireless':o+=E(67,72,3,3,'#6c9c88')
    if k=='gaming':o+=P('M36 30 L66 36 67 64 37 70Z','none','#b193f5',5)+L('M34 28 L65 35','#e6caff',1.5,.8)
    if k=='studio':
        for y in range(31,73,7):o+=L(f'M33 {y} H67',h,1.5,.55)
    if k=='mic':o+=P('M59 64 Q64 61 69 64 L69 72 Q64 75 59 72Z',h,d,1)
    return o

def export_sources(root):
    import cairosvg
    items=[]
    for key,name,slot,kind,scale,d,m,h in CATALOG:
        text=svg({'head':head,'face':face,'neck':neck,'audio':audio}[slot](kind,d,m,h),d,m,h)
        p=root/'art'/f'wardrobe-{key}.svg';p.write_text(text)
        with Image.open(io.BytesIO(cairosvg.svg2png(bytestring=text.encode(),output_width=256,output_height=256))) as im:
            im=im.convert('RGBA');im.save(p.with_suffix('.png'))
        items.append(dict(key=key,name=name,slot=slot.capitalize(),cat=slot.capitalize()))
    (root/'wardrobe_catalog.json').write_text(json.dumps(items,indent=2)+'\n')
    (root/'wardrobe.js').write_text('// Generated by wardrobe_art.py\nvar items = '+json.dumps(items)+'\nvar slots = '+json.dumps({r[0]:r[2] for r in CATALOG})+'\nfunction slotFor(key) { return typeof key === "string" && Object.prototype.hasOwnProperty.call(slots,key) ? slots[key] : "" }\n')

@lru_cache(maxsize=64)
def source(root,key):
    with Image.open(root/'art'/f'wardrobe-{key}.png') as im:
        im=im.convert('RGBA');box=im.getbbox()
        if im.size!=(256,256) or box is None:raise ValueError('rebuild full SVG source: '+key)
        return im.crop(box),box
def xy(x,y):return (round((x+M)*S),round((y+M)*S))
def line(out,pts,col,width):ImageDraw.Draw(out).line([xy(*p) for p in pts],fill=col,width=max(1,round(width*S)),joint='curve')
def turn(point,pivot,a):
    a=math.radians(a);x,y=point[0]-pivot[0],point[1]-pivot[1]
    return (pivot[0]+x*math.cos(a)-y*math.sin(a),pivot[1]+x*math.sin(a)+y*math.cos(a))
def paste(out,im,x,y,w,h,angle=0,flip=False):
    if flip:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    im=im.resize((max(1,round(w*S)),max(1,round(h*S))),Image.Resampling.LANCZOS)
    if angle:im=im.rotate(-angle,Image.Resampling.BICUBIC,expand=True)
    out.alpha_composite(im,(round((x+M)*S-im.width/2),round((y+M)*S-im.height/2)))
def registered_center(box,contact,target,w,h,angle=0,flip=False):
    """Register actual artwork contact, not its bounding box."""
    l,t,r,b=box
    ax=(contact[0]*2.56-l)/(r-l);ay=(contact[1]*2.56-t)/(b-t)
    if flip:ax=1-ax
    dx=(.5-ax)*w;dy=(.5-ay)*h
    return turn((target[0]+dx,target[1]+dy),target,angle)

def paste_registered(out,im,box,contact,target,w,h,angle=0,flip=False):
    center=registered_center(box,contact,target,w,h,angle,flip)
    paste(out,im,*center,w,h,angle,flip)

# Near flipper occludes throat garments during the reaching frames.
CLIMB_FLIPPER={
    1:[(0,17),(8,27),(13,39),(19,46),(27,48),(34,49),(39,53),(39,60),(34,64),(23,65),(12,61),(0,53)],
    2:[(0,36),(8,42),(15,47),(23,49),(29,49),(34,53),(33,59),(27,64),(18,65),(8,62),(0,57)],
    3:[(0,40),(8,46),(15,49),(21,49),(27,53),(27,59),(21,63),(12,64),(0,59)],
}
def climb_occlusion(name):
    m=re.fullmatch(r'climb([0-7])',name or '')
    if not m:return None
    k=(0,1,2,3,2,1,0,1)[int(m[1])]
    pts=CLIMB_FLIPPER.get(k)
    if not pts:return None
    a=Image.new('L',(SIZE*4,SIZE*4),255)
    ImageDraw.Draw(a).polygon([((x+M)*4,(y+M)*4) for x,y in pts],fill=0)
    return a.resize((SIZE,SIZE),Image.Resampling.LANCZOS)

def masks(base):
    a=Image.new('L',(SIZE,SIZE));a.paste(base.getchannel('A'),(M,M));b=Image.new('L',(SIZE,SIZE),255);sm=Image.new('L',(128,128),255)
    sm.putdata([0 if A>120 and R>130 and G>65 and G>1.6*B and R>1.05*G else 255 for R,G,B,A in base.getdata()]);b.paste(sm,(M,M));return a,b
def apply_masks(out,slot,mask,name=None):
    if slot in ('neck','face'):
        a=ImageChops.multiply(out.getchannel('A'),mask[1]);a=ImageChops.multiply(a,mask[0]) if slot=='neck' else a
        if slot=='neck':
            wing=climb_occlusion(name)
            if wing is not None:a=ImageChops.multiply(a,wing)
        out.putalpha(a)
    return out

def placements(p,row,root):
    key,name,slot,kind,scale,d,m,h=row;im,box=source(root,key);contact=design_contact(slot,kind)
    cx,cy=p.head;w0=p.head_width
    if slot=='head':
        # Scale by the contact span rather than the outer bounding rectangle.
        span=HEAD_CONTACT[kind][2]*2.56
        w=w0*.97*(box[2]-box[0])/span
        w=min(w,w0*(1.75 if kind in ('cowboy','panama','fedora','wizard','top') else 1.48))
        if kind=='hood':w=w0*1.42
        if kind=='royal':w*=1.04
        # Profile cap uses its own asymmetrical visor; symmetric hats use
        # a mild foreshortening, without reducing their contact height.
        hh=w*im.height/im.width
        # Low-profile caps: keep the anatomical seat and visor direction.
        if kind in ('cap','baseball'):
            w*=.84
            hh*=.68
        if kind=='royal':hh*=.88
        if kind=='wizard':hh*=.72
        if kind=='top':hh*=.84
        if kind=='beret':hh*=.85
        if p.facing and kind not in ('cap','baseball','hood','santa'):w*=.94
        target=hat_target(p,kind)
        yield contact,target,w,hh,p.tilt,kind in ('cap','baseball','santa') and p.facing>0
    elif slot=='face':
        eyes=list(p.eyes)
        # The head inclination is independent of foreshortened eye spacing.
        angle=p.tilt
        if len(eyes)==2 and not p.facing:
            a,b=sorted(eyes,key=lambda v:offset(v,(0,0),0)[0])
            measured=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));angle=min((measured-180,measured,measured+180),key=lambda x:abs(x-p.tilt))
        if kind=='monocle':eyes=eyes[:1]
        for i,(x,y) in enumerate(eyes):
            z=max(.77,min(1.25,w0/32));far=bool(i and p.facing)
            w=(6.3 if far else 12.8)*z;hh=(7.8 if far else 12.5)*z
            if isinstance(p,Anatomy):
                ew,eh=p.eye_sizes[i]; w=max(w*.88,min(w*1.12,ew*1.12)); hh=max(hh*.88,min(hh*1.12,eh*1.04))
            if kind in ('rectangle','classic','thin'):hh*=.90
            if kind in ('sun','aviator','gaming'):w*=1.04
            yield contact,(x,y),w,hh,angle,False
    elif slot=='neck':
        w=p.neck_width*scale*(1.08 if kind in ('scarf','knit','plaid') else 1.03);hh=w*im.height/im.width
        if kind=='tie':hh=23*w0/32
        if kind=='chain':hh=w*.50
        yield contact,p.neck,w,hh,p.tilt,kind in ('scarf','knit','plaid') and p.facing>0
    else:
        ears=p.ears if isinstance(p,Anatomy) else tuple(offset(p.head,(side*w0*.46,w0*.07),p.tilt) for side in ((-1,1) if not p.facing else (-p.facing,)))
        for center in ears:
            w=max(8.0,w0*.33)*(1.04 if kind in ('studio','gaming') else 1)
            yield contact,center,w,w*1.32,p.tilt,False

def fit(p,row,root):
    key,name,slot,kind,scale,d,m,h=row;im,box=source(root,key);out=Image.new('RGBA',(SIZE*S,SIZE*S));cx,cy=p.head
    placements_=list(placements(p,row,root))
    if slot=='face':
        eyes=[q[1] for q in placements_]
        if p.facing and kind!='monocle':
            ex,ey=eyes[0];rear=offset(p.head,(-p.facing*p.head_width*.42,0),p.tilt)
            line(out,[(ex,ey),rear],d,1.65);line(out,[(ex,ey-.5),rear],h,.55)
        if len(eyes)>1:
            line(out,eyes,d,1.9);line(out,[(x,y-.5) for x,y in eyes],m,.7)
    if slot=='audio':
        r=p.head_width*.46;ey=p.head_width*.07;top=-p.head_width*.55
        steps=range(0,33) if not p.facing else range(0,27) if p.facing>0 else range(6,33)
        pts=[offset(p.head,(r*math.cos(math.pi+i*math.pi/32),ey+(ey-top)*math.sin(math.pi+i*math.pi/32)),p.tilt) for i in steps]
        line(out,pts,d,4.5);line(out,pts,m,3.1);line(out,pts,h,.65)
    for contact,target,w,hh,angle,flip in placements_:
        paste_registered(out,im,box,contact,target,w,hh,angle,flip)
    if slot=='face' and kind=='monocle':
        ex,ey=placements_[0][1];pts=[offset((ex,ey),(3,4),p.tilt),offset((ex,ey),(5,9),p.tilt),offset((ex,ey),(3,13),p.tilt)];line(out,pts,d,1.5);line(out,pts,h,.6)
    if slot=='audio' and kind in ('mic','gaming'):
        center=placements_[-1][1];sign=p.facing or -1
        pts=[center,offset(center,(sign*4,5),p.tilt),offset(center,(sign*10,8),p.tilt)]
        line(out,pts,d,2.1);line(out,pts,m,1);line(out,[pts[-1],offset(pts[-1],(sign*2,0),p.tilt)],h,2)
    return out.resize((SIZE,SIZE),Image.Resampling.LANCZOS)

def frame_entries(root):
    frames=root/'frames';names=[p.stem for p in frames.glob('*.png') if family(p.stem)];names+=extra_names(frames)+reaction_names()+[f'work-{n:02}' for n in range(36)]+[f'dance-{n:02}' for n in range(48)];assert len(names)==len(set(names))==599;return sorted(names)
@lru_cache(maxsize=2)
def sheet(root,k):return Image.open(root/'frames'/f'{k}.png').convert('RGBA')
def get_frame(root,name):
    for k in REACTIONS:
        if name.startswith(k+'-'):
            n=int(name.rsplit('-',1)[1]);x=n%10*128;y=n//10*128;return sheet(root,k).crop((x,y,x+128,y+128))
    with Image.open(root/('art' if name.startswith(('work-','dance-')) else 'frames')/(name+'.png')) as im:return im.convert('RGBA')
def actual_pose(base,name):
    if name.startswith('dance-'):
        cx,top,w=head_cap(base,name);ey=top+18.5;return Pose((cx,top+w*.48),top,w,((cx+3.5,ey),(cx-9.5,ey-.2)),(cx-.5,ey+16.5),26,0,0)
    return pose_for(base,name) if family(name) else None
@lru_cache(maxsize=3)
def templates(root,facing):
    eyes=((55,40),) if facing==-1 else ((73,40),) if facing==1 else ((57,40),(70,40));neck=(61,56) if facing==-1 else (67,56) if facing==1 else (62,57);p=Pose((64,40),21,34,eyes,neck,26,0,facing)
    return tuple(fit(p,row,root) for row in CATALOG)
@lru_cache(maxsize=2)
def calibrated_map(root):
    return json.loads((root/'anatomy_landmarks.json').read_text())

def render_pose(args):
    root,name,*selection=args;base=get_frame(root,name);mask=masks(base)
    p=Anatomy(**calibrated_map(root)[name]) if (root/'anatomy_landmarks.json').exists() else calibrate(base,name)
    layers=[]
    for row in (selection[0] if selection else CATALOG):
        key,_,slot,*_=row;out=apply_masks(fit(p,row,root),slot,mask,name)
        b=out.getchannel('A').point(lambda v:255 if v>=32 else 0).getbbox()
        if not b or min(b[:2])<=0 or max(b[2:])>=SIZE:raise ValueError(f'Empty/clipped layer {key} {name}: {b}')
        layers.append(out)
    return layers

def render_page(args):
    root,page,names,*selection=args
    catalog=selection[0] if selection else CATALOG
    keys=[row[0] for row in catalog]
    atlases=[Image.new('RGBA',(SIZE*4,SIZE*2)) for _ in keys]
    for i,name in enumerate(names):
        for key,atlas,layer in zip(keys,atlases,render_pose((root,name,catalog))):
            atlas.paste(layer,((i%4)*SIZE,(i//4)*SIZE))
            if name=='idle0':layer.crop(layer.getbbox()).save(root/'art'/f'icon-{key}.png')
    for key,atlas in zip(keys,atlases):
        atlas.save(root/'art'/f'atlas-{key}-{page}.png',compress_level=4)
    return len(names)

def build(root=ROOT):
    export_sources(root);names=frame_entries(root)
    from dataclasses import asdict
    # Identical original pixels MUST have identical attachment geometry,
    # including transitions between different animation families.
    groups={};poses={}
    for name in names:
        base=get_frame(root,name);digest=hashlib.sha256(base.tobytes()).hexdigest()
        groups.setdefault(digest,[]).append(name);poses[name]=asdict(calibrate(base,name))
    for same in groups.values():
        best=min(same,key=lambda n:(0 if not n.startswith(('laugh-30-','victory-30-')) else 1 if n.startswith('victory-30-') else 2,n))
        for name in same:poses[name]=poses[best]
    (root/'anatomy_landmarks.json').write_text(json.dumps(poses,separators=(',',':'))+'\n')
    calibrated_map.cache_clear()
    pack_atlases(root,names)

def pack_atlases(root,names,selection=None):
    """Eight-pose pages built directly without temporary individual PNGs."""
    groups={}
    for name in names:
        match=re.fullmatch(r'(.*?)([0-9]+)',name)
        group=match.group(1).rstrip('-') if match else name
        index=int(match.group(2)) if match else 0
        groups.setdefault(group,[]).append((index,name))
    mapping={};pages={};art=root/'art'
    for group,entries in sorted(groups.items()):
        ordered=[n for _,n in sorted(entries)]
        for start in range(0,len(ordered),8):
            page=group+'-'+str(start//8);pages[page]=ordered[start:start+8]
            for i,n in enumerate(pages[page]):mapping[n]=[page,i%4,i//4]
    with ProcessPoolExecutor(max_workers=min(4,os.cpu_count() or 1)) as pool:
        total=0
        for i,count in enumerate(pool.map(render_page,((root,page,names,selection or CATALOG) for page,names in pages.items())),1):
            total+=count
            if i%8==0 or i==len(pages):print(f'Fitted {total}/{len(mapping)} poses ({i}/{len(pages)} pages)',flush=True)
    # The release stores only atlases, not thousands of duplicate PNGs.
    (root/'wardrobe_atlas.json').write_text(json.dumps(mapping,separators=(',',':'))+'\n')
    js=root/'wardrobe.js';s=js.read_text().split('\nvar frameMap = ')[0].rstrip()
    js.write_text(s+'\nvar frameMap = '+json.dumps(mapping,separators=(',',':'))+"""
function frameTile(raw,key) {
    if(!slotFor(key) || typeof raw !== "string")return null
    var name=raw.split("/").pop().replace(/\\.png$/, "")
    if(!Object.prototype.hasOwnProperty.call(frameMap,name))return null
    var frame=frameMap[name]
    return {source:"art/atlas-"+key+"-"+frame[0]+".png",col:frame[1],row:frame[2]}
}
""")
    assets=[*sorted(art.glob('atlas-*.png')),*sorted(art.glob('icon-*.png'))]
    (root/'wardrobe.sha256').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in assets))
    (art/'wardrobe-v5.txt').write_text(f'{len(KEYS)} accessories, {len(mapping)} poses, {len(pages)} atlas pages per item, {SIZE}px padded overlays\n')
    print(f'Packed {len(mapping)} poses into {len(pages)} pages per item',flush=True)
if __name__=='__main__':build()
