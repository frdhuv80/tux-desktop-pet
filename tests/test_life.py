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
        assert not cfg['music'] and not cfg['sounds'] and cfg['weather']=='rain' and cfg['outfit']=={}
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

import toy
monitors=[
    {'name':'HDMI-A-1','x':0,'y':0,'width':1920,'height':1080,'scale':1},
    {'name':'DP-1','x':-1280,'y':0,'width':2560,'height':1440,'scale':2},
    {'name':'DP-2','x':1920,'y':0,'width':1920,'height':1080,'scale':1,'transform':1},
]
assert toy.select_monitor(monitors,{'x':-100,'y':300},'follow')['name']=='DP-1'
assert toy.select_monitor(monitors,{'x':2000,'y':1800},'follow')['name']=='DP-2'
assert toy.select_monitor(monitors,{'x':-100,'y':300},'HDMI-A-1')['name']=='HDMI-A-1'
assert toy.select_monitor([],{'x':0,'y':0},'follow') is None
from io import BytesIO
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    with patch.object(life,'CONFIG',root),patch.object(life,'RUNTIME',root):
        assert life.menu_event()==''
        life.atomic_json(root/'tux-wardrobe.json',{'id':'wardrobe1','time':life.time.time()})
        assert life.menu_event()=='wardrobe1'
        settings=life.DEFAULTS.copy()
        with patch.object(life.urllib.request,'urlopen') as request:
            assert life.weather_mode(settings)=='none'
            settings['weather']='auto'
            assert life.weather_mode(settings)=='none'
            request.assert_not_called()
        settings.update(weather_lat='50',weather_lon='20')
        with patch.object(life.urllib.request,'urlopen',return_value=BytesIO(b'{"current":{"weather_code":61,"temperature_2m":12}}')) as request:
            assert life.weather_mode(settings)=='rain'
            assert life.weather_mode(settings)=='rain'
            assert request.call_count==1
        settings.update(weather_lat='999')
        assert life.weather_mode(settings)=='none'
print('OK: wardrobe events, scaled and rotated monitors, opt-in weather and cache')

for app in ['kitty','Alacritty','com.mitchellh.ghostty','code','dev.zed.Zed','jetbrains-idea','foot']:
    assert life.is_work_window({'class':app})
assert life.is_work_window({'class':'unknown','initialClass':'kitty'})
for app in ['firefox','steam','discord','not-a-kitty','']:
    assert not life.is_work_window({'class':app,'title':'kitty terminal'})
assert not life.is_work_window(None)
with patch.object(life.subprocess,'run') as run:
    run.return_value.stdout='{"class":"kitty","title":"private command"}'
    assert life.work_focused()
    run.assert_called_once_with(['hyprctl','-j','activewindow'],capture_output=True,text=True,timeout=1,check=True)
print('OK: exact editor/terminal class matching without reading titles or keys')

with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    with patch.object(life,'CONFIG',root):
        assert life.load_settings()['onboarding_seen'] is False
        assert life.load_settings()['ocr'] is True
        for key,value in [('accessory','crown'),('accessory','crown'),('accessory','scarf'),('accessory','bowtie'),('onboarding_seen','true'),('ocr','false')]:
            with patch.object(sys,'argv',['life.py','set',key,value]):
                life.main()
        settings=life.load_settings()
        assert settings['outfit']=={'head':'crown','neck':'bowtie'}
        assert settings['onboarding_seen'] and not settings['ocr']
        with patch.object(sys,'argv',['life.py','set','accessory','none']):life.main()
        assert life.load_settings()['outfit']=={}
        life.atomic_json(root/'life.json',{'accessory':['crown','scarf','bowtie']})
        assert life.load_settings()['outfit']=={}
print('OK: exclusive slots, replacement, removal, onboarding persistence and OCR preferences')

with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    with patch.object(life,'CONFIG',root):
        life.atomic_json(root/'life.json',{'accessory':'crown'})
        assert life.load_settings()['outfit']=={'head':'crown'}
        combo={'head':'crown','face':'glasses','neck':'scarf','audio':'headphones'}
        life.update_settings({'outfit':combo,'music':False})
        assert life.load_settings()['outfit']==combo
        life.update_settings({'accessory':'bowtie'})
        assert life.load_settings()['outfit']==dict(combo,neck='bowtie')
        try:life.update_settings({'outfit':{'head':['cap','crown']}})
        except ValueError:pass
        else:raise AssertionError('invalid outfit accepted')
        assert life.load_settings()['outfit']==dict(combo,neck='bowtie')
        life.update_settings({'outfit':{}})
        assert life.load_settings()['outfit']=={}
        assert not life.load_settings()['music']
print('OK: old settings migration, simultaneous accessories, conflicts, invalid values, atomic patch')

with tempfile.TemporaryDirectory() as d:
    with patch.object(life,'CONFIG',Path(d)):
        assert life.load_settings()['ui_theme']=='dark'
        for theme in ('light','oled','dark'):
            life.update_settings({'ui_theme':theme})
            assert life.load_settings()['ui_theme']==theme
        try:life.update_settings({'ui_theme':'invalid'})
        except ValueError:pass
        else:raise AssertionError('invalid theme accepted')
        assert life.load_settings()['ui_theme']=='dark'
print('OK: persistent themes and invalid theme rejection')

assert 'snow' not in life.DEFAULTS and 'activities' not in life.DEFAULTS
