"""Optional, local desktop signals and persistent pet preferences."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import math
import fcntl
import urllib.request
import urllib.parse

CONFIG = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'tux-desktop-pet'
RUNTIME = Path(os.environ.get('XDG_RUNTIME_DIR') or (CONFIG/'runtime'))
DEFAULTS = dict(music=True, battery=True, terminal=True, cursor=True,
                sounds=False, performance=False, outfit={}, outfit_presets=[], weather='none', companion=False,
                follow_monitor=False, work=True, ocr=True, onboarding_seen=False, ui_theme='dark', effects='balanced', accent='gold', weather_lat='', weather_lon='')
# A single generated catalog is shared by Python and QML; legacy IDs remain stable.
CATALOG = json.loads((Path(__file__).resolve().parent/'wardrobe_catalog.json').read_text(encoding='utf-8'))
SLOTS = {slot: tuple(item['key'] for item in CATALOG if item['slot'].lower()==slot)
         for slot in ('head','face','neck','audio')}
ACCESSORIES = ('none',)+tuple(item['key'] for item in CATALOG)
WEATHER = ('none','rain','cold','sun','auto')
MAX_PRESETS=12
def normalize_outfit(value):
    if not isinstance(value,dict):return {}
    return {slot:item for slot,choices in SLOTS.items()
            if isinstance((item:=value.get(slot)),str) and item in choices}
def normalize_presets(value):
    if not isinstance(value,list):return []
    result=[];seen=set()
    for item in value[:MAX_PRESETS]:
        if not isinstance(item,dict):continue
        name=item.get('name')
        if not isinstance(name,str):continue
        name=name.strip()
        if not name or len(name)>32 or any(ord(ch)<32 or ord(ch)==127 for ch in name) or name.lower() in seen:continue
        outfit=normalize_outfit(item.get('outfit'))
        seen.add(name.lower());result.append({'name':name,'outfit':outfit})
    return result
def item_slot(item):
    return next((slot for slot,choices in SLOTS.items() if item in choices),None)
def replace_item(outfit,item):
    result=normalize_outfit(outfit)
    if item=='none':return {}
    slot=item_slot(item)
    if not slot:raise ValueError('invalid accessory')
    result[slot]=item
    return result

def read_json(path,limit=262144):
    with path.open('rb') as f:
        raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError('JSON file exceeds size limit')
    try:return json.loads(raw)
    except RecursionError as exc:raise ValueError("JSON nesting limit") from exc

def load_settings():
    try:
        raw=read_json(CONFIG/'life.json')
    except (OSError, ValueError):
        raw={}
    if not isinstance(raw,dict):
        raw={}
    result={**DEFAULTS, "outfit":{}, "outfit_presets":[]}
    for key,value in raw.items():
        if key in DEFAULTS and isinstance(DEFAULTS[key],bool) and type(value) is bool:
            result[key]=value
        elif key=='outfit':
            result[key]=normalize_outfit(value)
        elif key=='outfit_presets':
            result[key]=normalize_presets(value)
        elif key=='ui_theme' and value in ('dark','light','oled'):
            result[key]=value
        elif key=='effects' and value in ('performance','balanced','ultra'):
            result[key]=value
        elif key=='accent' and value in ('gold','ice','mint','rose','violet'):
            result[key]=value
        elif key=='weather' and value in WEATHER:
            result[key]=value
        elif key in ('weather_lat','weather_lon') and isinstance(value,str):
            result[key]=value
    if 'outfit' not in raw and isinstance(raw.get('accessory'),str) and raw['accessory'] in ACCESSORIES:
        result['outfit']=replace_item({},raw['accessory'])
    return result

def atomic_json(path,data):
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,'w') as f:
            json.dump(data,f)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def update_settings(changes):
    if not isinstance(changes,dict):raise ValueError('expected object')
    CONFIG.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (CONFIG/'life.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        settings=load_settings()
        for key,value in changes.items():
            if key=='accessory':
                settings['outfit']=replace_item(settings['outfit'],value)
                continue
            if key not in DEFAULTS:raise ValueError('unknown setting')
            if isinstance(DEFAULTS[key],bool):
                if type(value) is not bool:raise ValueError('expected boolean')
            elif key=='outfit':
                if not isinstance(value,dict) or normalize_outfit(value)!=value:raise ValueError('invalid outfit slots')
                value=normalize_outfit(value)
            elif key=='outfit_presets':
                if not isinstance(value,list) or normalize_presets(value)!=value:raise ValueError('invalid outfit presets')
                value=normalize_presets(value)
            elif key in ('weather_lat','weather_lon'):
                if not isinstance(value,str):raise ValueError('expected coordinates')
                if value:
                    n=float(value)
                    if not math.isfinite(n) or abs(n)>(90 if key=='weather_lat' else 180):raise ValueError('invalid coordinates')
            elif key=='weather' and value not in WEATHER:raise ValueError('invalid weather')
            elif key=='ui_theme' and value not in ('dark','light','oled'):raise ValueError('invalid theme')
            elif key=='effects' and value not in ('performance','balanced','ultra'):raise ValueError('invalid effects')
            elif key=='accent' and value not in ('gold','ice','mint','rose','violet'):raise ValueError('invalid accent')
            settings[key]=value
        atomic_json(CONFIG/'life.json',settings)
        return settings

def read_text(path,default=''):
    try:
        return path.read_text().strip()
    except OSError:
        return default

def battery_info(root=Path('/sys/class/power_supply')):
    batteries=[]
    for path in root.glob('*'):
        if read_text(path/'type')!='Battery':
            continue
        try:
            level=int(read_text(path/'capacity'))
        except ValueError:
            continue
        if 0<=level<=100:
            batteries.append((level,read_text(path/'status')))
    if not batteries:
        return {'level':-1,'charging':False}
    return {'level':round(sum(v for v,_ in batteries)/len(batteries)),
            'charging':any(s in ('Charging','Full') for _,s in batteries)}

def music_playing():
    if not shutil.which('playerctl'):
        return False
    try:
        result=subprocess.run(['playerctl','-a','status'],capture_output=True,text=True,timeout=1)
        return 'Playing' in result.stdout.splitlines()
    except (OSError,subprocess.SubprocessError):
        return False

def terminal_event():
    try:
        data=read_json(RUNTIME/'tux-terminal-event.json')
        if not isinstance(data,dict) or not isinstance(data.get('id'),str) or type(data.get('time')) not in (int,float) or not math.isfinite(data['time']) or time.time()-data['time']>15 or data['time']>time.time()+1:
            return None
        if data['kind'] not in ('win','loss'):
            return None
        return data
    except (OSError,ValueError,TypeError,KeyError):
        return None

def read_profile():
    try:
        obj=read_json(CONFIG/'life-profile.json')
        if not isinstance(obj,dict):
            return 0
        return max(-10,min(10,int(obj.get('mood',0))))
    except (OSError,ValueError,TypeError,OverflowError):
        return 0

def menu_event():
    try:
        d=read_json(RUNTIME/'tux-wardrobe.json')
        return str(d['id']) if isinstance(d,dict) and type(d.get('time')) in (int,float) and math.isfinite(d['time']) and 0<=time.time()-d['time']<30 else ''
    except (OSError,ValueError,TypeError,KeyError):
        return ''

def weather_mode(settings):
    mode=settings['weather']
    if mode!='auto':
        return mode
    try:
        lat,lon=float(settings['weather_lat']),float(settings['weather_lon'])
        if not (-90<=lat<=90 and -180<=lon<=180):return 'none'
    except (ValueError,TypeError):
        return 'none'
    cache=CONFIG/'weather-cache.json'
    try:
        data=read_json(cache)
        if data['coords']==[lat,lon] and 0<=time.time()-data['time']<1800 and data.get('mode') in ('none','cold','rain','sun'):
            return data['mode']
    except (OSError,ValueError,TypeError,KeyError):
        pass
    # Cache failures as well, to avoid repeated requests. No location lookup.
    mode='none'
    try:
        query=urllib.parse.urlencode(dict(latitude=lat,longitude=lon,current='temperature_2m,weather_code'))
        with urllib.request.urlopen('https://api.open-meteo.com/v1/forecast?'+query,timeout=3) as response:
            current=json.loads(response.read(65536))['current']
        code=int(current['weather_code'])
        mode='cold' if current['temperature_2m']<=5 or code in (71,73,75,77,85,86) else 'rain' if code>=51 else 'sun' if code<=1 else 'none'
    except (OSError,ValueError,TypeError,KeyError):
        pass
    try:
        atomic_json(cache,dict(coords=[lat,lon],time=time.time(),mode=mode))
    except OSError:
        pass
    return mode

WORK_CLASSES=frozenset((
    'kitty','alacritty','foot','footclient','wezterm','org.wezfurlong.wezterm',
    'com.mitchellh.ghostty','ghostty','konsole','org.kde.konsole',
    'gnome-terminal','org.gnome.terminal','org.gnome.console','kgx',
    'xterm','st','terminator','tilix','org.gnome.podman-desktop',
    'code','code-oss','visual-studio-code','com.visualstudio.code','vscodium',
    'codium','cursor','zed','dev.zed.zed','sublime_text','sublime-text',
    'jetbrains-idea','jetbrains-idea-ce','jetbrains-pycharm','jetbrains-pycharm-ce',
    'jetbrains-webstorm','jetbrains-clion','jetbrains-rustrover','jetbrains-goland',
    'neovide','nvim-qt','org.kde.kate','kate','org.gnome.texteditor'
))
def is_work_window(data):
    if not isinstance(data,dict):return False
    return any(isinstance(data.get(k),str) and data[k].strip().lower() in WORK_CLASSES
               for k in ('class','initialClass'))

def work_focused():
    # Inspect app class only. Never read window titles, shell commands or key presses.
    try:
        result=subprocess.run(['hyprctl','-j','activewindow'],capture_output=True,text=True,timeout=1,check=True)
        return is_work_window(json.loads(result.stdout))
    except (OSError,ValueError,subprocess.SubprocessError):
        return False

def snapshot():
    settings=load_settings()
    return {'settings':settings,'playing':settings['music'] and music_playing(),
            'battery':battery_info() if settings['battery'] else {'level':-1,'charging':False},
            'terminal':terminal_event() if settings['terminal'] else None,'mood':read_profile(),
            'wardrobe':menu_event(),'weather_mode':weather_mode(settings),
            'working':settings['work'] and not settings['performance'] and work_focused()}

def sound(kind):
    if not load_settings()['sounds']:
        return
    # Use standard desktop sound theme when available; never download media.
    if shutil.which('canberra-gtk-play'):
        try:
            subprocess.run(['canberra-gtk-play','-i',{'win':'complete','loss':'dialog-warning','pet':'message-new-instant'}[kind]],timeout=2,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except (OSError,subprocess.SubprocessError):
            pass

def bind_wardrobe(start):
    """Repair the three Tux shortcuts without replacing unrelated bindings."""
    import shlex
    if not os.environ.get('HYPRLAND_INSTANCE_SIGNATURE') or not shutil.which('hyprctl'):
        return False
    launcher='bash '+shlex.quote(str(Path(start).resolve()))
    commands={'A':launcher+' --wardrobe','B':launcher+' --toy ball','F':launcher+' --toy fish'}
    try:
        def call(*args):
            return subprocess.run(['hyprctl',*args],capture_output=True,text=True,timeout=4)
        r=call('-j','binds')
        if r.returncode:raise ValueError('cannot inspect binds')
        binds=json.loads(r.stdout)
        if not isinstance(binds,list):raise ValueError('invalid binds response')
        result=True
        for key,command in commands.items():
            matches=[b for b in binds if isinstance(b,dict) and b.get('modmask')==72 and (str(b.get('key','')).upper()==key or b.get('keycode')=={'A':38,'B':56,'F':41}[key]) and b.get('submap','') in ('','default',None)]
            if matches:
                # An unrelated binding is never overwritten. Existing legacy
                # Tux shortcuts remain valid if they point at the installed path.
                if not any(b.get('dispatcher')=='exec' and ('tux-desktop-pet' in str(b.get('arg','')) or str(Path(start).resolve()) in str(b.get('arg',''))) and (('--wardrobe' in str(b.get('arg',''))) if key=='A' else (('toy.py' in str(b.get('arg','')) or '--toy' in str(b.get('arg',''))) and ('ball' if key=='B' else 'fish') in str(b.get('arg','')))) for b in matches):
                    print(f'Win + Alt + {key}: existing binding preserved');result=False
                continue
            r=call('keyword','bind',f'SUPER ALT, {key}, exec, '+command)
            if r.returncode==0 and r.stdout.strip()=='ok':
                print(f'Win + Alt + {key}: enabled (Hyprlang)');continue
            expression=f'hl.bind("SUPER + ALT + {key}", hl.dsp.exec_cmd('+json.dumps(command,ensure_ascii=False)+'))'
            r=call('eval',expression)
            if r.returncode==0 and r.stdout.strip()=='ok':
                print(f'Win + Alt + {key}: enabled (Lua)');continue
            print(f'Win + Alt + {key}: registration rejected:',r.stdout.strip() or r.stderr.strip());result=False
        return result
    except (OSError,ValueError,TypeError,subprocess.SubprocessError) as exc:
        print('Tux shortcut registration:',exc)
        return False

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='action')
    term=sub.add_parser('terminal');term.add_argument('status',type=int)
    setp=sub.add_parser('set');setp.add_argument('key',choices=tuple(DEFAULTS)+('accessory',));setp.add_argument('value')
    patchp=sub.add_parser('patch');patchp.add_argument('json_changes')
    profile=sub.add_parser('mood');profile.add_argument('value',type=int)
    snd=sub.add_parser('sound');snd.add_argument('kind',choices=('win','loss','pet'))
    sub.add_parser('wardrobe')
    bind=sub.add_parser('bind-wardrobe');bind.add_argument('start')
    args=p.parse_args()
    if args.action=='bind-wardrobe':
        bind_wardrobe(args.start)
    elif args.action=='wardrobe':
        atomic_json(RUNTIME/'tux-wardrobe.json',{'id':str(time.time_ns()),'time':time.time()})
    elif args.action=='terminal':
        if load_settings()['terminal']:
            atomic_json(RUNTIME/'tux-terminal-event.json',{'kind':'win' if args.status==0 else 'loss','id':str(time.time_ns()),'time':time.time()})
    elif args.action in ('set','patch'):
        try:
            if args.action=='patch':
                changes=json.loads(args.json_changes)
            else:
                key,value=args.key,args.value
                if key in DEFAULTS and isinstance(DEFAULTS[key],bool):
                    if value not in ('true','false'):raise ValueError('expected true or false')
                    value=value=='true'
                elif key in ('outfit','outfit_presets'):value=json.loads(value)
                changes={key:value}
            update_settings(changes)
        except (ValueError,TypeError,OSError) as exc:p.error(str(exc))
    elif args.action=='mood':
        atomic_json(CONFIG/'life-profile.json',{'mood':max(-10,min(10,args.value))})
    elif args.action=='sound':
        sound(args.kind)
    else:
        print(json.dumps(snapshot()))

if __name__=='__main__':
    main()
