"""Render and exercise the actual Qt Quick panel with a local mock shell controller."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('QT_QUICK_BACKEND','software')
os.environ.setdefault('QT_QUICK_CONTROLS_STYLE','Basic')
import sys, shutil
from pathlib import Path
from PySide6.QtCore import QUrl, QPoint, QPointF, Qt, qInstallMessageHandler
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView, QQuickItem
from PySide6.QtTest import QTest
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
harness=root/'ui_harness.qml'
shutil.copyfile(Path(__file__).with_name('ui_harness.qml'),harness)
messages=[]
def log(mode,ctx,message):
    messages.append(message)
    print(message, file=sys.stderr)
qInstallMessageHandler(log)
app=QGuiApplication([])
view=QQuickView()
view.setResizeMode(QQuickView.SizeRootObjectToView)
view.setSource(QUrl.fromLocalFile(str(harness)))
assert view.status()==QQuickView.Ready, [e.toString() for e in view.errors()]
view.resize(900,620);view.show();view.requestActivate()
QTest.qWait(500)
obj=view.rootObject()
def walk(item):
    yield item
    for child in item.childItems():yield from walk(child)
def find(name):
    return next(x for x in walk(obj) if x.objectName()==name and x.isVisible())
def panel():return find('panel')
def settings():
    value=obj.property('settings')
    return value.toVariant() if hasattr(value,'toVariant') else value
def shot(name):
    QTest.qWait(180)
    im=view.grabWindow()
    assert not im.isNull(),name
    assert im.save(str(out/(name+'.png'))),name
def click(name):
    item=find(name)
    pt=item.mapToScene(QPointF(item.width()/2,item.height()/2))
    if (pt.y()>view.height()-38 or pt.y()<100) and name not in ('skipGuide','nextGuide','backGuide','helpButton','closeButton') and not name.startswith('tab-'):
        scroll=find('contentScroll')
        scroll.setProperty('contentY',max(0,min(scroll.property('contentHeight')-scroll.height(),scroll.property('contentY')+pt.y()-view.height()/2)))
        QTest.qWait(120)
        pt=item.mapToScene(QPointF(item.width()/2,item.height()/2))
    assert 0<=pt.x()<view.width() and 0<=pt.y()<view.height(),(name,pt)
    QTest.mouseClick(view,Qt.LeftButton,Qt.NoModifier,QPoint(round(pt.x()),round(pt.y())))
    QTest.qWait(140)
assert panel().property('guideStep')==0
shot('01-welcome')
click('nextGuide');assert panel().property('guideStep')==1
shot('02-outfit-guide')
click('nextGuide');assert panel().property('guideStep')==2
shot('03-privacy-guide')
click('backGuide');assert panel().property('guideStep')==1
click('nextGuide');click('nextGuide');assert settings()['onboarding_seen']
for name in ('crown','glasses','scarf','headphones'):click('item-'+name)
assert settings()['outfit']=={'head':'crown','face':'glasses','neck':'scarf','audio':'headphones'}
shot('04-wardrobe')
click('item-cap');assert settings()['outfit']['head']=='cap'
assert len(settings()['outfit'])==4
click('item-scarf');assert 'neck' not in settings()['outfit']
click('category-Neck');click('item-bowtie');assert settings()['outfit']['neck']=='bowtie'
click('category-All');click('preview-Walk');assert panel().property('previewMode')=='Walk'
click('preview-Dance');assert panel().property('previewMode')=='Dance'
click('preview-Work');assert panel().property('previewMode')=='Work'
click('preview-Idle')
click('tab-Behaviour');assert panel().property('page')=='Behaviour'
click('setting-music');assert not settings()['music']
shot('05-behaviour')
click('setting-ocr');assert not settings()['ocr']
for key in ('work','cursor','snow','activities','companion','terminal','battery','sounds','performance'):
    before=settings()[key];click('setting-'+key);assert settings()[key]!=before,key
for mode in ('rain','cold','sun','auto','none'):
    click('weather-'+mode);assert settings()['weather']==mode,mode
click('tab-Displays');click('setting-follow_monitor');assert settings()['follow_monitor']
shot('06-displays')
click('tab-Appearance')
for theme in ('light','oled','dark'):
    click('theme-'+theme);assert settings()['ui_theme']==theme
    click('tab-Wardrobe');shot('theme-'+theme);click('tab-Appearance')
shot('07-appearance')
click('tab-Wardrobe');click('clearOutfit');assert settings()['outfit']=={}
click('helpButton');assert panel().property('showGuide')
click('skipGuide');assert not panel().property('showGuide')
view.resize(440,560);QTest.qWait(250);shot('08-compact')
click('item-crown');assert settings()['outfit']=={'head':'crown'}
click('item-glasses');assert settings()['outfit']['face']=='glasses'
view.resize(900,620);QTest.qWait(180)
click('clearOutfit');assert settings()['outfit']=={}
control_panel=panel()
click('closeButton');assert not control_panel.isVisible()
view.close()
harness.unlink()
bad=[s for s in messages if any(k in s for k in ('ReferenceError','TypeError','Binding loop','Cannot assign','Unable to assign','Cannot anchor','Cannot open:','Error loading','QML Image: Cannot open','is not a type','Required property'))]
assert not bad,bad
print('OK: actual QML rendered; guide, outfit slots, filters, animation modes, toggles, themes, compact viewport, help and close tested')
