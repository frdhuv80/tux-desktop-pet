import sys, subprocess, json, pathlib, os, time, tempfile, math
p=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR') or (pathlib.Path.home()/'.cache/tux-desktop-pet'))/'tux-pet-toy.json'
def query(s): return json.loads(subprocess.check_output(['hyprctl','-j',s],text=True,timeout=1))
def select_monitor(monitors,cursor,choice):
    if not isinstance(monitors,list):return None
    monitors=[m for m in monitors if isinstance(m,dict) and not m.get('disabled') and m.get('dpmsStatus') is not False and isinstance(m.get('name'),str) and all(type(m.get(k)) in (int,float) and math.isfinite(m[k]) for k in ('x','y','width','height')) and m['width']>0 and m['height']>0 and type(m.get('scale',1)) in (int,float) and math.isfinite(m.get('scale',1)) and m.get('scale',1)>0 and type(m.get('transform',0)) is int]
    if not monitors:return None
    if choice=='follow':
        for m in monitors:
            scale=m.get('scale',1) or 1
            w,h=m['width']/scale,m['height']/scale
            if m.get('transform',0)%2:w,h=h,w
            if m['x']<=cursor['x']<m['x']+w and m['y']<=cursor['y']<m['y']+h:return m
        return next((m for m in monitors if m.get('focused')),monitors[0])
    return next((m for m in monitors if m['name']==choice),next((m for m in monitors if m.get('focused')),monitors[0]))
def valid_number(v):return type(v) in (int,float) and math.isfinite(v)
def valid_point(v):return isinstance(v,dict) and all(valid_number(v.get(k)) for k in ('x','y'))
def client_platform(client,monitor,workspace):
    # Hyprland may omit geometry for an unmapped/transitional client.
    if not isinstance(client,dict) or not client.get('mapped') or client.get('hidden'):return None
    ws=client.get('workspace');at=client.get('at');size=client.get('size')
    if not isinstance(ws,dict) or ws.get('id')!=workspace or client.get('monitor')!=monitor.get('id'):return None
    if not all(isinstance(v,(list,tuple)) and len(v)>=2 and all(valid_number(n) for n in v[:2]) for v in (at,size)):return None
    if size[0]<=0 or size[1]<=0 or not isinstance(client.get('address'),str):return None
    return dict(x=at[0]-monitor['x'],y=at[1]-monitor['y'],w=size[0],id=client['address'])
def visible_platforms(clients,monitor,workspace):
    # Hyprland keeps covered tiled clients mapped during fullscreen/maximize.
    # A covered window is not a physical surface for Tux or the weather layer.
    entries=[]
    for client in clients:
        platform=client_platform(client,monitor,workspace)
        if platform is not None:
            entries.append((client,platform))
    if not entries:return []
    fullscreen=[entry for entry in entries if entry[0].get('fullscreen') in (1,2)]
    if fullscreen:
        # Compositor fullscreen (1=maximized, 2=fullscreen) is authoritative.
        # fullscreenClient is only the requested client state, not visibility.
        front=min(fullscreen,key=lambda e: e[0].get('focusHistoryID') if type(e[0].get('focusHistoryID')) is int and e[0]['focusHistoryID']>=0 else math.inf)
        return [front[1]]
    scale=monitor.get('scale',1) or 1
    width,height=monitor['width']/scale,monitor['height']/scale
    if monitor.get('transform',0)%2:width,height=height,width
    reserved=monitor.get('reserved',[0,0,0,0])
    if not isinstance(reserved,(list,tuple)) or len(reserved)!=4 or not all(valid_number(n) and n>=0 for n in reserved):reserved=[0,0,0,0]
    left,top,right,bottom=reserved
    # Some clients maximize by resizing rather than setting fullscreen. Only
    # trust this geometric fallback for the focused client, with a small gap.
    gap=24
    for client,plat in entries:
        if client.get('focusHistoryID')!=0:continue
        x,y,w,h=plat['x'],plat['y'],plat['w'],client['size'][1]
        if x<=left+gap and y<=top+gap and x+w>=width-right-gap and y+h>=height-bottom-gap:
            return [plat]
    return [plat for _,plat in entries]
def main():
    if len(sys.argv)>1 and sys.argv[1]!='--world':
        kind=sys.argv[1]
        if kind not in ('ball','fish'):raise SystemExit('usage: toy.py ball|fish')
        c=query('cursorpos')
        if not valid_point(c):raise SystemExit('Invalid Hyprland cursor position')
        p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        fd,tmp=tempfile.mkstemp(dir=p.parent)
        try:
            with os.fdopen(fd,'w') as out:json.dump(dict(kind=kind,x=c['x'],y=c['y'],id=str(time.time_ns()),time=time.time()),out)
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        return
    try:
        ms=query('monitors');c=query('cursorpos');
        if not valid_point(c):print('{}');return
        m=select_monitor(ms,c,sys.argv[2] if len(sys.argv)>2 else 'default')
        if m is None:print('{}');return
        w=query('clients');a=m.get('activeWorkspace',{}).get('id')
        if not isinstance(w,list):w=[]
        platforms=visible_platforms(w,m,a)
        try:
            with p.open('rb') as event:
                stat=os.fstat(event.fileno())
                toy=json.loads(event.read(4097)) if 0<=time.time()-stat.st_mtime<60 and stat.st_size<=4096 else None
            if not isinstance(toy,dict) or toy.get('kind') not in ('ball','fish') or not (type(toy.get('id')) is int or isinstance(toy.get('id'),str) and toy['id'].isdigit()) or not all(valid_number(toy.get(k)) for k in ('x','y')):toy=None
            if toy:
                toy['id']=str(toy['id']);toy['time']=stat.st_mtime
        except (OSError,ValueError,RecursionError):toy=None
        print(json.dumps(dict(monitor=m['name'],x=c['x']-m['x'],y=c['y']-m['y'],ox=m['x'],oy=m['y'],windows=platforms,toy=toy)))
    except (OSError,ValueError,KeyError,TypeError,AttributeError,OverflowError,subprocess.SubprocessError):print('{}')
if __name__=='__main__':main()
