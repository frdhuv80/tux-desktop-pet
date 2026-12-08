import sys, tempfile, json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import life
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    with patch.object(life,'CONFIG',root),patch.object(life,'RUNTIME',root):
        assert life.load_settings()['music']
        (root/'life.json').write_text('{broken')
        assert life.load_settings()==life.DEFAULTS
        life.atomic_json(root/'life.json',{'music':False,'sounds':'yes','weather':'rain','accessory':'invalid'})
        cfg=life.load_settings()
        assert not cfg['music'] and not cfg['sounds'] and cfg['weather']=='rain' and cfg['accessory']=='none'
        life.atomic_json(root/'life-profile.json',{'mood':100})
        assert life.read_profile()==10
        life.atomic_json(root/'tux-terminal-event.json',{'kind':'loss','id':'x','time':life.time.time()})
        assert life.terminal_event()['kind']=='loss'
        life.atomic_json(root/'tux-terminal-event.json',{'kind':'loss','id':'x','time':life.time.time()-100})
        assert life.terminal_event() is None
    assert life.battery_info(root)['level']==-1
    b=root/'BAT0';b.mkdir()
    for name,value in {'type':'Battery','capacity':'12','status':'Discharging'}.items():
        (b/name).write_text(value)
    assert life.battery_info(root)=={'level':12,'charging':False}
    (b/'status').write_text('Charging')
    assert life.battery_info(root)['charging']
with patch.object(life.shutil,'which',return_value=None):
    assert not life.music_playing()
print('OK: preferences, battery, profile, terminal expiration, missing music dependency')
