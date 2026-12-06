import sys, subprocess, json, pathlib, os, time
p=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR','/tmp'))/'tux-pet-toy.json'
if len(sys.argv)>1:
 x,y=map(int,subprocess.check_output(['hyprctl','cursorpos'],text=True).strip().split(',')); q=p.with_suffix('.tmp');q.write_text(json.dumps(dict(kind=sys.argv[1],x=x,y=y,id=time.time_ns())));q.replace(p)
else:
 def query(s): return json.loads(subprocess.check_output(['hyprctl','-j',s],text=True,timeout=1))
 try:
  ms=query('monitors'); m=next((m for m in ms if m['name']=='HDMI-A-1'),ms[0]); c=query('cursorpos'); w=query('clients'); a=m['activeWorkspace']['id']; print(json.dumps(dict(x=c['x']-m['x'],y=c['y']-m['y'],ox=m['x'],oy=m['y'],windows=[dict(x=i['at'][0]-m['x'],y=i['at'][1]-m['y'],w=i['size'][0],id=i['address']) for i in w if i.get('mapped') and not i.get('hidden') and i['workspace']['id']==a and i['monitor']==m['id']],toy=json.loads(p.read_text()) if p.exists() and time.time()-p.stat().st_mtime<60 else None)))
 except Exception: print('{}')
