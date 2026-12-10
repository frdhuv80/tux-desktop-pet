"""Actual launcher/helper executions; simulated compositor and qs CLI endpoints."""
import json,os,subprocess,sys,tempfile,time,shutil,signal,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='tux-runtime-') as tmp:
    t=Path(tmp); b=t/'bin';b.mkdir();runtime=t/'runtime';runtime.mkdir();config=t/'config';config.mkdir()
    log=t/'calls.jsonl'; binds=t/'binds.json';binds.write_text('[]')
    env={**os.environ,'PATH':str(b)+':'+os.environ['PATH'],'XDG_RUNTIME_DIR':str(runtime),'XDG_CONFIG_HOME':str(config),'HYPRLAND_INSTANCE_SIGNATURE':'test','TUX_TEST_LOG':str(log),'TUX_TEST_BINDS':str(binds),'TUX_IN_SHELL':'1'}
    script='''#!/usr/bin/env python3
import sys,os,json,pathlib
args=sys.argv[1:];name=pathlib.Path(sys.argv[0]).name
with open(os.environ['TUX_TEST_LOG'],'a') as f:f.write(json.dumps([name,*args])+'\\n')
if name in ('qs','quickshell'):
    if args[0]=='ipc' and os.environ.get('TUX_IPC_FAIL'):sys.exit(1)
    sys.exit(0)
if name=='grim':
    sys.stdout.buffer.write(pathlib.Path(os.environ['TUX_TEST_IMAGE']).read_bytes());sys.exit(0)
p=pathlib.Path(os.environ['TUX_TEST_BINDS'])
if args[:2]==['-j','binds']:print(p.read_text())
elif args[:2]==['-j','cursorpos']:print(json.dumps({'x':-40,'y':125}))
elif args[:2]==['-j','monitors']:print(json.dumps([{'id':1,'name':'DP-1','x':-1280,'y':0,'width':2560,'height':1440,'scale':2,'focused':True,'activeWorkspace':{'id':1}}]))
elif args[:2]==['-j','clients']:print(json.dumps([{'mapped':True,'workspace':{'id':1},'monitor':1,'at':[-500,100],'size':[300,200],'address':'0x123'},{'mapped':True,'workspace':{'id':1},'monitor':1,'size':None}]))
elif args[:2]==['-j','activewindow']:print(json.dumps({'class':'steam_app_730','address':'0x123','at':[-500,100],'size':[300,200]}))
elif args[:2]==['keyword','bind']:
    if os.environ.get('TUX_FORCE_LUA'): print('unsupported');sys.exit(1)
    key=args[2].split(',')[1].strip(); command=args[2].split(', exec, ',1)[1];data=json.loads(p.read_text());data.append(dict(modmask=72,key=key,dispatcher='exec',arg=command));p.write_text(json.dumps(data));print('ok')
elif args[0]=='eval':print('ok')
else:sys.exit(1)
'''
    for name in ('quickshell','hyprctl','grim'):
        f=b/name;f.write_text(script);f.chmod(0o755)
    def run(*args,extra=None,expect=0):
        r=subprocess.run(args,cwd=ROOT,env={**env,**(extra or {})},capture_output=True,text=True,timeout=30)
        assert r.returncode==expect,(args,r.returncode,r.stdout,r.stderr);return r.stdout
    def launch(*args,**kw):return run('bash','start.sh',*args,**kw)
    assert re.fullmatch(r'Tux Desktop Pet [0-9]+(?:\.[0-9]+)+(?:[^\n]*)\n',launch('--version'));launch('--toy',expect=2);launch('--toy','bad',expect=2)
    launch('--demo');launch('--status');launch('--stop');launch('--restart');launch('--wardrobe-debug');launch('--wardrobe');launch('--wardrobe',extra={'TUX_IPC_FAIL':'1'})
    assert json.loads((runtime/'tux-wardrobe.json').read_text())['id'].isdigit()
    assert {x['key'] for x in json.loads(binds.read_text())}=={'A','B','F'}
    # A subsequent registration does not duplicate existing bindings.
    run(sys.executable,'life.py','bind-wardrobe',str(ROOT/'start.sh'))
    assert len(json.loads(binds.read_text()))==3
    # Unrelated user binding is left untouched; Lua path tested separately.
    binds.write_text(json.dumps([dict(modmask=72,key='A',dispatcher='exec',arg='user-other-app')]))
    run(sys.executable,'life.py','bind-wardrobe',str(ROOT/'start.sh'),extra={'TUX_FORCE_LUA':'1'})
    assert len(json.loads(binds.read_text()))==1
    assert any(json.loads(l)[1]=='eval' for l in log.read_text().splitlines())
    for kind in ('ball','fish'):
        launch('--toy',kind);world=json.loads(run(sys.executable,'toy.py','--world','follow'))
        assert world['toy']['kind']==kind and isinstance(world['toy']['id'],str)
        assert world['x']==1240 and world['y']==125 and len(world['windows'])==1
    launch('--terminal','0');assert json.loads(run(sys.executable,'life.py'))['terminal']['kind']=='win'
    launch('--terminal','1');assert json.loads(run(sys.executable,'life.py'))['terminal']['kind']=='loss'
    # Real OCR engine, not a mocked tesseract. Synthetic text image.
    im=Image.new('RGB',(900,260),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',75);d.text((35,65),'DEFEAT',font=font,fill='black');png=t/'banner.png';im.save(png)
    assert run(sys.executable,'gamewatch.py','--image',str(png)).strip()=='loss'
    ru=Image.new('RGB',(900,260),'white');ImageDraw.Draw(ru).text((30,65),'ПОРАЖЕНИЕ',font=font,fill='black');ru_path=t/'ru.png';ru.save(ru_path)
    assert run(sys.executable,'gamewatch.py','--image',str(ru_path),extra={'TUX_OCR_LANGS':'rus'}).strip()=='loss'
    assert 'capture and OCR OK' in launch('--check',extra={'TUX_TEST_IMAGE':str(png)})
    # The actual worker scans a mock game capture, emitting real OCR result.
    proc=subprocess.Popen([sys.executable,'gamewatch.py'],cwd=ROOT,env={**env,'TUX_TEST_IMAGE':str(png)},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    import select
    try:
        ready=select.select([proc.stdout],[],[],15)[0];assert ready,'watch did not emit';assert json.loads(proc.stdout.readline())['kind']=='loss'
    finally:
        proc.terminate();proc.communicate(timeout=10)
    assert proc.returncode==0
    # Disabled automatic OCR must not invoke grim, even in a supported focused game.
    run(sys.executable,'life.py','patch','{"ocr":false}')
    before=sum(json.loads(line)[0]=='grim' for line in log.read_text().splitlines())
    proc=subprocess.Popen([sys.executable,'gamewatch.py'],cwd=ROOT,env={**env,'TUX_TEST_IMAGE':str(png)},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:time.sleep(3)
    finally:proc.terminate();proc.communicate(timeout=10)
    assert proc.returncode==0
    assert sum(json.loads(line)[0]=='grim' for line in log.read_text().splitlines())==before
    print('PASS OCR disabled: no new grim captures across several worker cycles')
    # Inspect the actual battery helper with synthetic sysfs inputs.
    sys.path.insert(0,str(ROOT));import life
    bat=t/'power'/'BAT0';bat.mkdir(parents=True);(bat/'type').write_text('Battery');(bat/'capacity').write_text('12');(bat/'status').write_text('Discharging');assert life.battery_info(t/'power')=={'level':12,'charging':False}
    (bat/'status').write_text('Charging');assert life.battery_info(t/'power')['charging']
print('PASS executed launcher routes, A/B/F Hyprlang and Lua command paths (mock IPC), conflict handling, real toy/event files, cursor snapshot, real English Tesseract, real watcher event + shutdown, battery helper')
