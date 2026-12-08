"""Render the real shell before and after, replacing only platform IPC and timer input.

The Qt item scene retains original images, clothes, sprite selection, animation
state, physics, toys, effects and mouse handlers. No generated/interpolated art.
It is not a test of the Quickshell compositor protocol or live monitor polling.
"""
import os, re, sys, json, subprocess
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
os.environ.setdefault("QT_QUICK_BACKEND","software")
os.environ.setdefault("QT_QUICK_CONTROLS_STYLE","Basic")
from PySide6.QtCore import QUrl, QMetaObject, Qt, qInstallMessageHandler
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView
from PySide6.QtTest import QTest
from PIL import Image, ImageDraw
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
before=subprocess.check_output(["git","show","510d1f0333fe92e40ae6f968256def333c8ab069:shell.qml"],text=True)
after=(root/"shell.qml").read_text()

def isolate_processes(s):
    # Process declarations are top-level, with a line-start marker. Balance
    # braces while skipping quoted strings, so JavaScript blocks remain intact.
    pat=re.compile(r"^ Process\s*\{",re.M)
    while (m:=pat.search(s)):
        start=m.start();i=m.end();depth=1;quote=None
        while i<len(s) and depth:
            ch=s[i]
            if quote:
                if ch=="\\":i+=2;continue
                if ch==quote:quote=None
            elif ch in ('"',"'","`"):quote=ch
            elif ch=="{":depth+=1
            elif ch=="}":depth-=1
            i+=1
        assert depth==0,"unbalanced process"
        block=s[start:i]
        name=re.search(r"\bid:\s*(\w+)",block).group(1)
        s=s[:start]+" QtObject { id: "+name+"; property bool running: false; property var command: [] }"+s[i:]
    return s

def adapt(source,modern):
    s=re.sub(r"^import Quickshell.*\n","",source,flags=re.M)
    s=s.replace("ShellRoot {\n PanelWindow {","Rectangle {",1)
    assert "PanelWindow {" not in s
    s=s.rstrip();assert s.endswith("}");s=s[:-1]
    s=re.sub(r"^ (?:screen:|anchors \{|exclusionMode:|WlrLayershell\.|mask:).*$","",s,flags=re.M)
    s=s.replace("readonly property bool outputAvailable: Quickshell.screens.length > 0","property bool outputAvailable: true")
    s=re.sub(r"^ IpcHandler .*\\n","",s,flags=re.M)
    s=isolate_processes(s)
    s=re.sub(r"^ Timer \{.*$","",s,flags=re.M)
    # Item.state exists on the mock root but not on the original PanelWindow.
    s=re.sub(r"\bstate\(","setMotionState(",s)
    s=s.replace('color: "transparent"','color: "#292e32"',1)
    s=s.replace('var now=Date.now();','var now=win.testNow;',1)
    assert "var now=win.testNow;" in s
    s=s.replace("height-112)","height-142)",1)
    s=s.replace(" Item {id: pet;",''' Rectangle {x:0;y:win.floorY+112;width:parent.width;height:30;color:"#3b4247"}
 Repeater {model:win.platforms;Rectangle {required property var modelData;x:modelData.x;y:modelData.y;width:modelData.w;height:24;color:"#50595f"}}
 Item {id: pet;''',1)
    extra='''
 property real testNow: 1000
 property string testScenario: ""
 onTestScenarioChanged: {
     ready=true;lastTick=testNow;clock=0;age=0;quiet=0
     lifeSettings={music:false,battery:false,terminal:false,cursor:false,sounds:false,performance:false,work:false,ocr:true,companion:false,outfit:{head:"crown",face:"glasses",neck:"scarf"}}
     profileLoaded=true;px=55;py=floorY;vx=0;vy=0;leftward=false
     mode="idle";nextAction=99;held=false;thrown=false;rage=0;happy=0;sulk=0;eat=0;slide=0
     carrying=false;toyKind="";toyHeld=false;reach="";cursorValid=false;platformId="";platforms=[];resultQueue=[];reaction=""
     if(testScenario==="walk" || testScenario==="jitter"){mode="walk";vx=65}
     if(testScenario==="run"){mode="run";vx=240}
     if(testScenario==="jump"){mode="jump";vy=-430;vx=115}
     if(testScenario==="tumble" || testScenario==="throwLeft" || testScenario==="wallImpact"){mode="jump";px=testScenario==="throwLeft"?650:55;py=floorY-80;vx=testScenario==="throwLeft"?-380:testScenario==="wallImpact"?500:380;vy=-300;leftward=vx<0;thrown=true;detachCooldown=1.2;sulk=5}
     if(testScenario==="platform"){platforms=[{id:"test",x:35,y:245,w:600}];platformId="test";px=45;py=surface();mode="walk";vx=65}
     if(testScenario==="ball"){toyKind="ball";carrying=true;cursorValid=true;cursorX=px+90;cursorY=py-42;pickupDelay=0}
     if(testScenario==="fish"){toyKind="fish";toyHeld=true;toyX=px+90;toyY=py-42;pickupDelay=0}
     if(testScenario==="laser"){rage=2;mode="rage";py=floorY-120;targetX=550;targetY=100}
     MODERN
 }
 function testStep(){step()}
 '''
    extra=extra.replace("MODERN",'''physicsRemainder=0;gaitPhase=0''' if modern else "")
    return s.rstrip()[:-1]+extra+"\n}\n"

messages=[]
def log(mode,ctx,message):
    messages.append(message)
    print(message,file=sys.stderr)
qInstallMessageHandler(log)
app=QGuiApplication([])
scenes={"walk":(1.8,40),"run":(1.45,40),"jump":(1.45,40),"tumble":(2.65,40),"throwLeft":(2.65,40),"wallImpact":(2.2,40),"platform":(1.6,40),"jitter":(1.8,40),"ball":(1.65,40),"fish":(1.65,40),"laser":(1.2,40)}
all_stats={}
for scene,(seconds,period) in scenes.items():
    halves=[]
    for label,source,modern in (("before",before,False),("after",after,True)):
        path=root/("test_"+label+".qml");path.write_text(adapt(source,modern))
        view=QQuickView();view.setResizeMode(QQuickView.SizeRootObjectToView)
        view.setSource(QUrl.fromLocalFile(str(path)))
        assert view.status()==QQuickView.Ready,[e.toString() for e in view.errors()]
        view.resize(820,460);view.show();QTest.qWait(180)
        obj=view.rootObject();obj.setProperty("testScenario",scene)
        elapsed=0;frames=[];trace=[];durations=[]
        while elapsed<seconds*1000:
            dt=80 if scene=="jitter" and len(frames)%5==3 else period
            obj.setProperty("testNow",obj.property("testNow")+dt)
            assert QMetaObject.invokeMethod(obj,"testStep",Qt.DirectConnection)
            QTest.qWait(3)
            im=view.grabWindow();assert not im.isNull()
            im=im.convertToFormat(im.Format.Format_RGBA8888)
            buf=im.bits()
            pic=Image.frombytes("RGBA",(im.width(),im.height()),bytes(buf)).convert("RGB")
            frames.append(pic);durations.append(dt)
            trace.append({k:obj.property(k) for k in ("px","py","vx","vy","mode","carrying","toyKind","reaction")})
            elapsed+=dt
        all_stats[scene+"-"+label]=trace
        if modern:
            assert all(0<=r["py"]<=obj.property("floorY")+1 for r in trace),scene
            if scene=="platform":assert all(abs(r["py"]-133)<1 for r in trace),trace[-1]
            if scene=="jitter":assert abs(trace[-1]["px"]-(55+65*elapsed/1000))<1.1,trace[-1]
            if scene in ("tumble","throwLeft"):
                assert not obj.property("thrown") and obj.property("rage")<=0,trace[-1]
                assert any(r["mode"]=="land" for r in trace),scene
            if scene=="wallImpact":assert any(r["mode"]=="rage" for r in trace),scene
            if scene in ("ball","fish"):
                assert obj.property("toyKind")=="",(scene,trace[-1])
                assert abs(trace[-1]["vy"])<.5 and abs(trace[-1]["py"]-obj.property("floorY"))<.5,(scene,trace[-1])
        halves.append((frames,durations));view.close();view.deleteLater();QTest.qWait(20);path.unlink()
    combined=[]
    for i,(a,b) in enumerate(zip(halves[0][0],halves[1][0])):
        # Crop empty space; keep actual rendered sprites at 1:1.
        crop={"walk":(0,300,350,460),"jitter":(0,300,350,460),"run":(0,295,570,460),"jump":(0,175,350,460),"platform":(0,110,350,270),"ball":(0,170,350,460),"fish":(0,170,350,460)}.get(scene,(0,0,820,460))
        w,h=crop[2]-crop[0],crop[3]-crop[1]
        sheet=Image.new("RGB",(2*w,h+28),"#1d2124")
        sheet.paste(a.crop(crop),(0,28));sheet.paste(b.crop(crop),(w,28))
        draw=ImageDraw.Draw(sheet);draw.text((8,8),"BEFORE  /  "+scene,fill="white");draw.text((w+8,8),"AFTER  /  "+scene,fill="white")
        combined.append(sheet)
    combined[0].save(out/(scene+".gif"),save_all=True,append_images=combined[1:],duration=halves[1][1],loop=0,disposal=2)
    print("OK: real Qt scene",scene)
# Exercise sleep and temporary loss of output on the same actual shell scene.
path=root/"test_resume.qml";path.write_text(adapt(after,True))
view=QQuickView();view.setResizeMode(QQuickView.SizeRootObjectToView)
view.setSource(QUrl.fromLocalFile(str(path)));assert view.status()==QQuickView.Ready,[e.toString() for e in view.errors()]
view.resize(820,460);view.show();QTest.qWait(100)
obj=view.rootObject();obj.setProperty("testScenario","sleep")
def advance(ms=40):
    obj.setProperty("testNow",obj.property("testNow")+ms)
    assert QMetaObject.invokeMethod(obj,"testStep",Qt.DirectConnection)
# Short left click must pet without entering drag mode.
from PySide6.QtCore import QPoint, QPointF
# Locate actual MouseArea recursively through visual children.
def visual_find(item,name):
    if item.objectName()==name:return item
    for child in item.childItems():
        found=visual_find(child,name)
        if found:return found
mouse=visual_find(obj,"petMouse")
assert mouse is not None
point=mouse.mapToScene(QPointF(mouse.width()/2,mouse.height()/2))
QTest.mouseClick(view,Qt.LeftButton,Qt.NoModifier,QPoint(round(point.x()),round(point.y())))
assert obj.property("happy")>0 and not obj.property("held")
obj.setProperty("happy",0);obj.setProperty("petPhase",0)
obj.setProperty("quiet",120);advance();assert obj.property("mode")=="sleep"
for _ in range(100):advance()
assert obj.property("mode")=="sleep"
QTest.qWait(80);assert view.grabWindow().save(str(out/"idle-sleep.png"))
pos=(obj.property("px"),obj.property("py"))
obj.setProperty("outputAvailable",False);advance(5000)
assert obj.property("outputInterrupted") and pos==(obj.property("px"),obj.property("py"))
view.resize(640,400);QTest.qWait(80)
obj.setProperty("outputAvailable",True);advance(100)
assert not obj.property("outputInterrupted")
assert obj.property("mode")=="idle" and obj.property("py")==obj.property("floorY")
assert 0<=obj.property("px")<=512
QTest.qWait(80);assert view.grabWindow().save(str(out/"idle-resumed.png"))
view.close();view.deleteLater();path.unlink()
print("OK: sleep stays in bounds, display absence pauses physics and output return restores a visible idle position")
(out/"motion-traces.json").write_text(json.dumps(all_stats,indent=2))
bad=[s for s in messages if any(k in s for k in ("ReferenceError","TypeError","Binding loop","Cannot assign","Unable to assign","Cannot open:","Error loading","QML Image: Cannot open","is not a type","Required property"))]
assert not bad,bad
print("OK: before/after Qt shell rendering and actual movement/interaction traces")
