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
