"""Local regression suite: actual package files, not a compositor simulation."""
import sys, tempfile, hashlib, json, re, subprocess, os, time
from pathlib import Path
from unittest.mock import patch
from collections import Counter
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import life, toy, gamewatch as g
import motion_art as m
import wardrobe_art as wa
from extra_attachments import extra_names, reaction_names

# All actual dictionary phrases, legacy OCR messages, ambiguous banners.
for phrase,kind in g.RESULTS.items():
    assert g.classify(phrase)==kind,(phrase,kind,g.classify(phrase))
    assert g.embedded_result(['zzztest '+phrase+' zzztest'])==kind,(phrase,kind)
for phrase in ('Брошен игроком ROMBI352','Брошен игроком KORTY149','Сброшен игроком ROMBI352','Killed by Someone','Respawn in 5 seconds'):
    assert g.classify(phrase)=='loss',(phrase,g.classify(phrase))
assert not g.classify('Victory\nDefeat')
assert not g.classify('zzztest Victory zzztest\nzzztest Defeat zzztest')
for cls in ('org.vinegarhq.Sober','steam_app_730','Minecraft 1.21','cs2','rocketleague.exe','r5apex.exe','eldenring.exe','osu!','terraria','valheim'):
    assert g.is_game_window({'class':cls}),cls
for cls in ('firefox','chromium','kitty','org.telegram.desktop','steam','lutris','discord','code','java','wine','heroic'):
    assert not g.is_game_window({'class':cls,'title':'Roblox victory'}),cls
assert g.region_geometry(-1920,20,800,600,[.25,.1,.5,.3])=='-1720,80 400x180'
for bad in (None,[],[0,0,0,1],[.8,0,.3,1],[0,0,1.1,1],[True,0,1,1],[0,0,float('nan'),1],['0',0,1,1]):
    assert g.region_geometry(10,20,800,600,bad)=='10,20 800x600',bad
with patch.object(g,'run',return_value=json.dumps({'class':'cs2','address':'0x1','at':[10,20],'size':[800,600]}).encode()):
    assert g.active_game()==('0x1','10,20 800x600')
with patch.object(g,'run',return_value=json.dumps({'class':'cs2','address':'0x1','at':[10,20],'size':[99999,99999]}).encode()):
    assert g.active_game() is None
cache=g.ReaderCache(['eng'],ttl=120,limit=2);reader=cache.get('a',0)
assert reader.edge.update('win');cache.get('b',1);assert cache.get('a',2) is reader;assert not reader.edge.update('win');cache.get('c',3);assert 'b' not in cache.entries;assert cache.get('a',124) is not reader
print(f'PASS OCR: {len(g.RESULTS)} phrases exact and embedded, ambiguity, class filtering, crop, bounds, cache')

with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    with patch.object(life,'CONFIG',root),patch.object(life,'RUNTIME',root):
        for broken in ('{broken','['*2000+'0'+']'*2000,'x'*262145):
            (root/'life.json').write_text(broken);assert life.load_settings()==life.DEFAULTS
        life.atomic_json(root/'life.json',{'accessory':'crown','snow':True,'activities':True,'weather':'auto','weather_lat':'12','weather_lon':'34'})
        assert life.load_settings()['outfit']=={'head':'crown'}
        assert not {'snow','activities','weather','weather_lat','weather_lon'} & life.load_settings().keys()
        combo={'head':'crown','face':'glasses','neck':'scarf','audio':'headphones'}
        life.update_settings({'outfit':combo,'music':False,'ocr':False,'onboarding_seen':True})
        for theme in ('dark','light','oled'):
            for effects in ('performance','balanced','ultra'):
                for accent in ('gold','ice','mint','rose','violet'):
                    life.update_settings({'ui_theme':theme,'effects':effects,'accent':accent})
                    cfg=life.load_settings(); assert (cfg['ui_theme'],cfg['effects'],cfg['accent'])==(theme,effects,accent);assert cfg['outfit']==combo
        presets=[{'name':'King','outfit':combo},{'name':'Studio','outfit':{'face':'aviators','audio':'headphones_studio','neck':'tie'}}]
        life.update_settings({'outfit_presets':presets})
        assert life.load_settings()['outfit_presets']==presets
        for slot,keys in life.SLOTS.items():
            for key in keys:
                life.update_settings({'outfit':{slot:key}});assert life.load_settings()['outfit']=={slot:key}
        life.update_settings({'outfit':combo})
        assert life.load_settings()['outfit_presets']==presets
        for invalid_presets in ([{'name':'x','outfit':{'head':'aviators'}}],[{'name':'x','outfit':{}},{'name':'X','outfit':{}}],[{'name':'','outfit':{}}],[{'name':'x'*33,'outfit':{}}],[{'name':str(i),'outfit':{}} for i in range(13)]):
            try:life.update_settings({'outfit_presets':invalid_presets})
            except ValueError:pass
            else:raise AssertionError(invalid_presets)
        saved=life.load_settings()
        for invalid in ({'effects':'bad'},{'accent':[]},{'ui_theme':'invalid'},{'outfit':{'head':['crown']}},{'weather_lat':'nan'},{'music':'false'}):
            try:life.update_settings(invalid)
            except ValueError:pass
            else:raise AssertionError(invalid)
            assert life.load_settings()==saved
        life.update_settings({'accessory':'bowtie'});assert life.load_settings()['outfit']==dict(combo,neck='bowtie')
        life.update_settings({'accessory':'none'});assert life.load_settings()['outfit']=={}
        for bad in ([],{'time':float('nan'),'id':'bad','kind':'win'},{'time':time.time(),'id':[],'kind':'win'}):
            life.atomic_json(root/'tux-terminal-event.json',bad);assert life.terminal_event() is None
        life.atomic_json(root/'tux-terminal-event.json',{'time':time.time(),'id':'good','kind':'win'});assert life.terminal_event()['kind']=='win'
        life.atomic_json(root/'tux-wardrobe.json',{'time':time.time(),'id':'good'});assert life.menu_event()=='good'
        assert not {'weather','weather_lat','weather_lon'} & life.load_settings().keys()
        assert not hasattr(life,'weather_mode') and 'weather_mode' not in life.snapshot()
        assert not any((ROOT/'art'/name).exists() for name in ('rain.png','snow.png','sun.png'))
        assert not life.music_playing() if not life.shutil.which('playerctl') else True
print('PASS preferences: corruption, 45 theme/effect/accent combinations, migration, exclusive slots, invalid input, event expiration, offline default')

monitors=[{'name':'HDMI-A-1','x':0,'y':0,'width':1920,'height':1080,'scale':1,'dpmsStatus':False}, {'name':'DP-1','x':-1280,'y':0,'width':2560,'height':1440,'scale':2,'focused':True}, {'name':'DP-2','x':1920,'y':0,'width':1920,'height':1080,'scale':1,'transform':1}, {'name':'broken','x':0,'y':0,'width':100,'height':100,'scale':0}]
assert toy.select_monitor(monitors,{'x':-100,'y':300},'follow')['name']=='DP-1'
assert toy.select_monitor(monitors,{'x':2000,'y':1800},'follow')['name']=='DP-2'
assert toy.select_monitor(monitors,{'x':-100,'y':300},'HDMI-A-1')['name']=='DP-1'
assert toy.select_monitor([monitors[0],monitors[3]],{'x':0,'y':0},'follow') is None
print('PASS monitor selection: negative coordinates, rotation, HiDPI, DPMS, invalid scale')

frames=ROOT/'frames';art=ROOT/'art'
for row in (ROOT/'frames.sha256').read_text().splitlines():
    digest,name=row.split('  ',1);assert hashlib.sha256((frames/name).read_bytes()).hexdigest()==digest,name
names=[p.stem for p in frames.glob('*.png') if m.pose_kind(p.stem)]
names+=extra_names(frames)+reaction_names()+[f'work-{n:02}' for n in range(36)]+[f'dance-{n:02}' for n in range(48)]
assert len(names)==len(set(names))==599,len(names)
mapping=json.loads((ROOT/'wardrobe_atlas.json').read_text())
assert set(mapping)==set(names) and len({tuple(v) for v in mapping.values()})==len(names)
assert len(wa.KEYS)==40 and len(set(wa.KEYS))==40
assert set(life.ACCESSORIES)==set(wa.KEYS)|{'none'}
from collections import defaultdict
pages=defaultdict(list)
for name,(page,col,row) in mapping.items():
    assert 0<=col<4 and 0<=row<2
    pages[page].append((name,col,row))
expected={f'atlas-{key}-{page}.png' for key in wa.KEYS for page in pages}|{f'icon-{key}.png' for key in wa.KEYS}
seen=set()
for row in (ROOT/'wardrobe.sha256').read_text().splitlines():
    digest,name=row.split('  ',1);assert name not in seen and name in expected
    assert hashlib.sha256((art/name).read_bytes()).hexdigest()==digest,name;seen.add(name)
assert seen==expected
for key in wa.KEYS:
    for page,poses in pages.items():
        with Image.open(art/f'atlas-{key}-{page}.png') as im:
            assert im.mode=='RGBA' and im.size==(768,384),(key,page)
            for name,col,row in poses:
                tile=im.crop((col*192,row*192,(col+1)*192,(row+1)*192));a=tile.getchannel('A')
                b=a.point(lambda v:255 if v>=32 else 0).getbbox()
                assert b and min(b[:2])>0 and max(b[2:])<192,(key,name,b)
                # Intermediate layers are optional, but when present verify atlas packing byte-for-byte.
                raw=art/f'layer-{key}-{name}.png'
                if raw.exists():
                    with Image.open(raw) as original:assert original.tobytes()==tile.tobytes(),(key,name)
print(f'PASS asset integrity: {len(names)} poses × {len(wa.KEYS)} accessories = {len(names)*len(wa.KEYS)} nonempty padded atlas tiles; {len(pages)} pages per item; SHA-256 verified')

qml=(ROOT/'WardrobePanel.qml').read_text();shell=(ROOT/'shell.qml').read_text()
assert not [k for k,v in Counter(re.findall(r'\bid\s*:\s*(\w+)',qml)).items() if v>1]
assert 'compactRow' not in qml
assert all(f'"{mode}"' in qml for mode in ('performance','balanced','ultra','Sleep','Climb','Jump','Fall'))
assert 'mask: Region { item: pet;' in shell and 'Region { item: menuMask }' in shell
assert 'Item {id:hitbox;anchors.fill:parent' in shell and 'FEED ME' not in shell and 'snowStart' not in shell
assert 'cache:false' in shell and 'stepPhysics(Motion.fixedDt)' in shell
assert shell.count('WardrobeOverlay {')==2 and 'WardrobeOverlay {' in qml
assert all(k in qml for k in ('wardrobeSearch','savePreset','wearPreset','removePreset','previewTime'))
assert 'cache:true' in (ROOT/'WardrobeOverlay.qml').read_text() and 'asynchronous:false' in (ROOT/'WardrobeOverlay.qml').read_text()
print('PASS QML static checks: unique panel IDs, required controls, input bounds, classic physics integration, retired features absent (not QML compilation)')
