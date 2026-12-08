"""Optional, local desktop signals and persistent pet preferences."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

CONFIG = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'tux-desktop-pet'
RUNTIME = Path(os.environ.get('XDG_RUNTIME_DIR') or (CONFIG/'runtime'))
DEFAULTS = dict(music=True, battery=True, terminal=True, cursor=True, snow=True,
                activities=True, sounds=False, performance=False, accessory='none', weather='none')
ACCESSORIES = ('none','glasses','headphones','hat')
WEATHER = ('none','rain','cold','sun')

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
        elif key=='accessory' and value in ACCESSORIES:
            result[key]=value
        elif key=='weather' and value in WEATHER:
            result[key]=value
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

def snapshot():
    settings=load_settings()
    return {'settings':settings,'playing':settings['music'] and music_playing(),
            'battery':battery_info() if settings['battery'] else {'level':-1,'charging':False},
            'terminal':terminal_event() if settings['terminal'] else None,'mood':read_profile()}

def sound(kind):
    if not load_settings()['sounds']:
        return
    # Use standard desktop sound theme when available; never download media.
    if shutil.which('canberra-gtk-play'):
        try:
            subprocess.run(['canberra-gtk-play','-i',{'win':'complete','loss':'dialog-warning','pet':'message-new-instant'}[kind]],timeout=2,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except (OSError,subprocess.SubprocessError):
            pass

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='action')
    term=sub.add_parser('terminal');term.add_argument('status',type=int)
    setp=sub.add_parser('set');setp.add_argument('key',choices=DEFAULTS);setp.add_argument('value')
    profile=sub.add_parser('mood');profile.add_argument('value',type=int)
    snd=sub.add_parser('sound');snd.add_argument('kind',choices=('win','loss','pet'))
    args=p.parse_args()
    if args.action=='terminal':
        if load_settings()['terminal']:
            atomic_json(RUNTIME/'tux-terminal-event.json',{'kind':'win' if args.status==0 else 'loss','id':str(time.time_ns()),'time':time.time()})
    elif args.action=='set':
        settings=load_settings()
        key,value=args.key,args.value
        if isinstance(DEFAULTS[key],bool):
            if value not in ('true','false'):p.error('expected true or false')
            value=value=='true'
        elif value not in (ACCESSORIES if key=='accessory' else WEATHER):
            p.error('invalid choice')
        settings[key]=value
        atomic_json(CONFIG/'life.json',settings)
    elif args.action=='mood':
        atomic_json(CONFIG/'life-profile.json',{'mood':max(-10,min(10,args.value))})
    elif args.action=='sound':
        sound(args.kind)
    else:
        print(json.dumps(snapshot()))

if __name__=='__main__':
    main()
