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
                sounds=False, performance=False, outfit={}, weather='none', companion=False,
                follow_monitor=False, work=True, ocr=True, onboarding_seen=False, ui_theme='dark', weather_lat='', weather_lon='')
ACCESSORIES = ('none','glasses','headphones','hat','scarf','crown','bowtie','cap')
WEATHER = ('none','rain','cold','sun','auto')
SLOTS = {'head': ('hat','cap','crown'), 'face': ('glasses',),
         'neck': ('scarf','bowtie'), 'audio': ('headphones',)}
def normalize_outfit(value):
    if not isinstance(value,dict):return {}
    return {slot:item for slot,choices in SLOTS.items()
            if isinstance((item:=value.get(slot)),str) and item in choices}
def item_slot(item):
    return next((slot for slot,choices in SLOTS.items() if item in choices),None)
def replace_item(outfit,item):
    result=normalize_outfit(outfit)
    if item=='none':return {}
    slot=item_slot(item)
    if not slot:raise ValueError('invalid accessory')
    result[slot]=item
    return result

def load_settings():
    try:
        raw=json.loads((CONFIG/'life.json').read_text())
    except (OSError, ValueError):
        raw={}
    if not isinstance(raw,dict):
        raw={}
    result=DEFAULTS.copy()
    for key,value in raw.items():
        if key in DEFAULTS and isinstance(DEFAULTS[key],bool) and type(value) is bool:
            result[key]=value
        elif key=='outfit':
            result[key]=normalize_outfit(value)
        elif key=='ui_theme' and value in ('dark','light','oled'):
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
            elif key in ('weather_lat','weather_lon'):
                if not isinstance(value,str):raise ValueError('expected coordinates')
                if value:
                    n=float(value)
                    if not math.isfinite(n) or abs(n)>(90 if key=='weather_lat' else 180):raise ValueError('invalid coordinates')
            elif key=='weather' and value not in WEATHER:raise ValueError('invalid weather')
            elif key=='ui_theme' and value not in ('dark','light','oled'):raise ValueError('invalid theme')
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
        data=json.loads((RUNTIME/'tux-terminal-event.json').read_text())
        if time.time()-data['time']>15 or data['time']>time.time()+1:
            return None
        if data['kind'] not in ('win','loss'):
            return None
        return data
    except (OSError,ValueError,TypeError,KeyError):
        return None

def read_profile():
    try:
        obj=json.loads((CONFIG/'life-profile.json').read_text())
        if not isinstance(obj,dict):
            return 0
        return max(-10,min(10,int(obj.get('mood',0))))
    except (OSError,ValueError,TypeError,OverflowError):
        return 0

def menu_event():
    try:
        d=json.loads((RUNTIME/'tux-wardrobe.json').read_text())
        return str(d['id']) if 0<=time.time()-d['time']<30 else ''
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
        data=json.loads(cache.read_text())
        if data['coords']==[lat,lon] and 0<=time.time()-data['time']<1800:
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
    """Register current session binding on both Hyprlang and Lua providers."""
    import shlex
    if not os.environ.get('HYPRLAND_INSTANCE_SIGNATURE') or not shutil.which('hyprctl'):
        return False
    command='bash '+shlex.quote(str(Path(start).resolve()))+' --wardrobe'
    try:
        def call(*args):
            return subprocess.run(['hyprctl',*args],capture_output=True,text=True,timeout=4)
        r=call('-j','binds')
        if r.returncode:raise ValueError('cannot inspect binds')
        binds=json.loads(r.stdout)
        matches=[b for b in binds if b.get('modmask')==72 and (str(b.get('key','')).upper()=='A' or b.get('keycode')==38) and b.get('submap','') in ('','default',None)]
        if matches:
            if any(b.get('dispatcher')=='exec' and '--wardrobe' in str(b.get('arg','')) and 'tux-desktop-pet' in str(b.get('arg','')) for b in matches):
                print('Win + Alt + A: already configured')
                return True
            print('Win + Alt + A: existing binding preserved')
            return False
        r=call('keyword','bind','SUPER ALT, A, exec, '+command)
        if r.returncode==0 and r.stdout.strip()=='ok':
            print('Win + Alt + A: enabled (Hyprlang)')
            return True
        # Newer Hyprland uses a Lua configuration provider.
        expression='hl.bind("SUPER + A + ALT", hl.dsp.exec_cmd('+json.dumps(command,ensure_ascii=False)+'))'
        expression=expression.replace('SUPER + A + ALT','SUPER + ALT + A')
        r=call('eval',expression)
        if r.returncode==0 and r.stdout.strip()=='ok':
            print('Win + Alt + A: enabled (Lua)')
            return True
        print('Win + Alt + A: registration rejected:',r.stdout.strip() or r.stderr.strip())
    except (OSError,ValueError,TypeError,subprocess.SubprocessError) as exc:
        print('Win + Alt + A:',exc)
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
                elif key=='outfit':value=json.loads(value)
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
