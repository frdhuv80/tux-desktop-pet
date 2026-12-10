import json,os,subprocess,sys,tempfile,zipfile,hashlib,shutil,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2:raise SystemExit('usage: test_install_update.py BASELINE.zip')
with tempfile.TemporaryDirectory(prefix='tux-install-') as temp:
    t=Path(temp);dest=t/'Tux install Кириллица';old=t/'old';cfg=t/'cfg';runtime=t/'runtime';runtime.mkdir(mode=0o700);cfg.mkdir(mode=0o700)
    env={**os.environ,'XDG_CONFIG_HOME':str(cfg),'XDG_RUNTIME_DIR':str(runtime)};env.pop('HYPRLAND_INSTANCE_SIGNATURE',None)
    def run(*args,expect=0):
        p=subprocess.run(args,env=env,capture_output=True,text=True,timeout=60);assert p.returncode==expect,(args,p.returncode,p.stdout,p.stderr);return p.stdout
    with zipfile.ZipFile(sys.argv[1]) as z:z.extractall(old)
    run('bash',str(old/'tux-desktop-pet/install.sh'),str(dest))
    with (dest/'outcomes.txt').open('a') as f:f.write('\nCUSTOM TEST PHRASE\n')
    (dest/'local-note.txt').write_text('keep')
    run(sys.executable,str(dest/'life.py'),'patch',json.dumps({'outfit':{'head':'crown'},'ui_theme':'oled'}))
    run('bash',str(ROOT/'install.sh'),str(dest));run('bash',str(ROOT/'install.sh'),str(dest))
    expected=run('bash',str(ROOT/'start.sh'),'--version')
    assert re.fullmatch(r'Tux Desktop Pet [0-9]+(?:\.[0-9]+)+(?:[^\n]*)\n',expected),expected
    assert run(str(dest/'start.sh'),'--version')==expected
    assert 'CUSTOM TEST PHRASE' in (dest/'outcomes.txt').read_text() and (dest/'outcomes.txt.dist').exists()
    assert json.loads(run(sys.executable,str(dest/'life.py')))['settings']['outfit']=={'head':'crown'}
    assert json.loads(run(sys.executable,str(dest/'life.py')))['settings']['ui_theme']=='oled'
    assert (dest/'WardrobeDebug.qml').is_file() and (dest/'anatomy_debug.js').is_file()
    for name in ('RUNTIME_UPDATE.md','fit_outfits.py','wardrobe_art.py','anatomy_landmarks.json','art/worn-crown.png','art/rain.png','art/wardrobe-crown.svg','art/crown.png'):
        assert not (dest/name).exists(),name
    for name in ('art/LICENSE','art/battery.png','art/charge.png','art/music.png'):
        assert (dest/name).is_file(),name
    for n in ('start.sh','install.sh','uninstall.sh'):assert os.access(dest/n,os.X_OK)
    link=t/'symlink';link.symlink_to(dest,target_is_directory=True);assert 'symlink' in subprocess.run(['bash',str(ROOT/'install.sh'),str(link)],env=env,text=True,capture_output=True).stderr
    manifest=dest/'.tux-install-manifest.json';owned=manifest.read_text();manifest.write_text(json.dumps(['local-note.txt']))
    run('bash',str(dest/'uninstall.sh'),str(dest),expect=1)
    assert (dest/'local-note.txt').read_text()=='keep' and (dest/'shell.qml').exists()
    manifest.write_text(owned)
    run('bash',str(dest/'uninstall.sh'),str(dest))
    assert not (dest/'shell.qml').exists() and (dest/'local-note.txt').read_text()=='keep' and (dest/'outcomes.txt').exists()
    assert (cfg/'tux-desktop-pet/life.json').exists()
print('PASS installed supplied baseline -> current checkout -> reinstall, executable permissions, Unicode/spaces, user preferences/dictionaries, symlink rejection, safe uninstall')
