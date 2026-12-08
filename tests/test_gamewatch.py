import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gamewatch as g

assert len(g.RESULTS) >= 2009, len(g.RESULTS)
for phrase, kind in g.RESULTS.items():
    assert g.embedded_result(['zzztest ' + phrase + ' zzztest']) == kind, (phrase, kind)
for text in ('Брошен игроком ROMBI352', 'Брошен игроком KORTY149', 'Сброшен игроком ROMBI352', 'Killed by Someone', 'Respawn in 5 seconds'):
    assert g.classify(text) == 'loss', (text, g.classify(text))
for cls in ('org.vinegarhq.Sober', 'steam_app_730', 'Minecraft 1.21', 'cs2'):
    assert g.is_game_window({'class': cls}), cls
for cls in ('firefox', 'chromium', 'kitty', 'org.telegram.desktop', 'steam', 'lutris'):
    assert not g.is_game_window({'class': cls, 'title':'Roblox victory'}), cls
g.run = lambda args: json.dumps({'class':'org.vinegarhq.Sober','address':'0x123','at':[10,20],'size':[800,600]}).encode()
assert g.active_game() == ('0x123','10,20 800x600')
g.run = lambda args: args
assert g.capture({'game_region':'10,20 800x600'}) == ['grim','-g','10,20 800x600','-t','png','-']
print('OK:', len(g.RESULTS), 'dictionary phrases; death messages, game window filtering, region capture')

# Region configuration: full window by default, case insensitive, exact classes.
for cls in ('rocketleague.exe','r5apex.exe','eldenring.exe','osu!','terraria','valheim','steam_app_1091500'):
    assert g.is_game_window({'class':cls}), cls
for cls in ('discord','code','java','wine','steam','heroic','org.mozilla.firefox'):
    assert not g.is_game_window({'class':cls,'title':'Victory'}), cls
assert g.region_geometry(-1920,20,800,600,[.25,.1,.5,.3]) == '-1720,80 400x180'
assert g.region_geometry(0,0,801,601,[.25,.1,.5,.3]) == '200,60 401x181'
for bad in (None, [], [0,0,0,1], [.8,0,.3,1], [0,0,1.1,1], [True,0,1,1], [0,0,float('nan'),1], ['0',0,1,1]):
    assert g.region_geometry(10,20,800,600,bad) == '10,20 800x600', bad
original = g.CFG
try:
    g.CFG = {'game_window_classes':['my-game'], 'game_regions':{'MY-GAME':[.25,.1,.5,.3]}}
    g.run = lambda args: json.dumps({'class':'My-Game','address':'0x123','at':[10,20],'size':[800,600]}).encode()
    assert g.active_game() == ('0x123','210,80 400x180')
    g.CFG = {'game_window_classes':{'my-game':[0,0,.5,.5]}}
    assert g.active_game() == ('0x123','10,20 400x300')
    g.CFG['game_regions']={'my-game':None}
    assert g.active_game() == ('0x123','10,20 800x600')
finally:
    g.CFG = original
import tempfile
with tempfile.TemporaryDirectory() as d:
    root=Path(d)/'root'; config=Path(d)/'config'
    root.mkdir();config.mkdir()
    (root/'games.json.dist').write_text('{"languages":["eng","rus"],"game_regions":{"cs2":[0,0,1,1]}}')
    (root/'games.json').write_text('{"game_window_classes":["custom"]}')
    (config/'games.json').write_text('{"game_regions":{"minecraft":[0,0,0.5,0.5]}}')
    merged=g.load_config(root,config)
    assert merged['languages']==['eng','rus']
    assert merged['game_window_classes']==['custom']
    assert len(merged['game_regions'])==2
print('OK: extra classes, custom crop, fallback and config precedence')

# Invalid config files and values must not prevent the watcher from starting.
with tempfile.TemporaryDirectory() as d:
    root=Path(d)/'root'; config=Path(d)/'config'
    root.mkdir(); config.mkdir()
    (root/'games.json.dist').write_text('{"languages":["eng","rus"],"game_regions":null}')
    (root/'games.json').write_text('{"languages":null,"game_regions":{"CS2":[0,0,1,1]}}')
    (config/'games.json').write_text('{"game_regions":{"cs2":[0,0,0.5,1]}}')
    assert g.load_config(root,config)['game_regions']=={'cs2':[0,0,.5,1]}
    (config/'games.json').write_text('{broken')
    assert g.load_config(root,config)['languages']==['eng','rus']
    (config/'games.json').write_text('{"languages":["eng",12]}')
    assert g.load_config(root,config)['languages']==['eng','rus']
for bad in (None, [1], ['1',2], [True,2]):
    g.run=lambda args: json.dumps({'class':'cs2','address':'0x1','at':bad,'size':[800,600]}).encode()
    assert g.active_game() is None
assert g.region_geometry(0,0,10,10,[10**400,0,1,1])=='0,0 10x10'
cache=g.ReaderCache(['eng'],ttl=120,limit=2)
reader=cache.get('a',0)
assert reader.edge.update('win')
cache.get('b',1)
assert cache.get('a',2) is reader
assert not cache.get('a',2).edge.update('win')
cache.get('c',3)
assert 'b' not in cache.entries
assert cache.get('a',124) is not reader
edge=g.Edge()
assert edge.update('loss') and not edge.update('loss')
assert not edge.update('') and not edge.update('')
assert edge.update('loss')
print('OK: malformed settings, window geometry, focus-switch deduplication, bounded cache')
