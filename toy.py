import sys, subprocess, json, pathlib, os, time, tempfile
p=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR') or (pathlib.Path.home()/'.cache/tux-desktop-pet'))/'tux-pet-toy.json'
def query(s): return json.loads(subprocess.check_output(['hyprctl','-j',s],text=True,timeout=1))
def select_monitor(monitors,cursor,choice):
    if not monitors:return None
    if choice=='follow':
        for m in monitors:
            scale=m.get('scale',1) or 1
            w,h=m['width']/scale,m['height']/scale
            if m.get('transform',0)%2:w,h=h,w
            if m['x']<=cursor['x']<m['x']+w and m['y']<=cursor['y']<m['y']+h:return m
        return next((m for m in monitors if m.get('focused')),monitors[0])
    return next((m for m in monitors if m['name']==choice),next((m for m in monitors if m['name']=='HDMI-A-1'),monitors[0]))
def main():
    if len(sys.argv)>1 and sys.argv[1]!='--world':
        kind=sys.argv[1]
        if kind not in ('ball','fish'):raise SystemExit('usage: toy.py ball|fish')
        c=query('cursorpos')
        p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        fd,tmp=tempfile.mkstemp(dir=p.parent)
        try:
            with os.fdopen(fd,'w') as out:json.dump(dict(kind=kind,x=c['x'],y=c['y'],id=time.time_ns()),out)
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        return
    try:
        ms=query('monitors');c=query('cursorpos');m=select_monitor(ms,c,sys.argv[2] if len(sys.argv)>2 else 'default')
        if m is None:print('{}');return
        w=query('clients');a=m['activeWorkspace']['id']
        try:
            toy=json.loads(p.read_text()) if time.time()-p.stat().st_mtime<60 else None
        except (OSError,ValueError):toy=None
        print(json.dumps(dict(monitor=m['name'],x=c['x']-m['x'],y=c['y']-m['y'],ox=m['x'],oy=m['y'],windows=[dict(x=i['at'][0]-m['x'],y=i['at'][1]-m['y'],w=i['size'][0],id=i['address']) for i in w if i.get('mapped') and not i.get('hidden') and i['workspace']['id']==a and i['monitor']==m['id']],toy=toy)))
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):print('{}')
if __name__=='__main__':main()
