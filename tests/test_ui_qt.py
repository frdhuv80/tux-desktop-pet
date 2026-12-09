"""Optional real Qt 6 rendering and input checks; mock controller, not Hyprland."""
import os,sys,shutil,tempfile
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('QT_QUICK_BACKEND','software')
os.environ.setdefault('QT_QUICK_CONTROLS_STYLE','Basic')
from pathlib import Path
from PySide6.QtCore import QUrl,QPoint,QPointF,Qt,qInstallMessageHandler
from PySide6.QtGui import QGuiApplication,QColor,QImage
from PySide6.QtQuick import QQuickView
from PySide6.QtTest import QTest
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1] if len(sys.argv)>1 else 'qt-previews').resolve();out.mkdir(parents=True,exist_ok=True)
messages=[]
def log(mode,ctx,message):messages.append(message);print(message,file=sys.stderr)
qInstallMessageHandler(log)
app=QGuiApplication([])
with tempfile.TemporaryDirectory(prefix='tux-qt-') as d:
    base=Path(d)
    for name in ('WardrobePanel.qml','WardrobeOverlay.qml','wardrobe.js','art','frames'):
        (base/name).symlink_to(root/name,target_is_directory=(root/name).is_dir())
    shutil.copyfile(root/'tests/ui_harness.qml',base/'ui_harness.qml')
    view=QQuickView();view.setColor(QColor('#1c2027'));view.setResizeMode(QQuickView.SizeRootObjectToView)
    view.setSource(QUrl.fromLocalFile(str(base/'ui_harness.qml')))
    assert view.status()==QQuickView.Ready,[e.toString() for e in view.errors()]
    view.resize(960,650);view.show();view.requestActivate();QTest.qWait(500)
    obj=view.rootObject()
    def walk(item):
        yield item
        for child in item.childItems():yield from walk(child)
    def find(name):return next(x for x in walk(obj) if x.objectName()==name and x.isVisible())
    def panel():return find('panel')
    def settings():
        v=obj.property('settings');return v.toVariant() if hasattr(v,'toVariant') else v
    def click(name):
        item=find(name);pt=item.mapToScene(QPointF(item.width()/2,item.height()/2))
        if name not in ('skipGuide','nextGuide','backGuide','helpButton','closeButton') and not name.startswith('tab-'):
            scroll=find('contentScroll');sp=scroll.mapToScene(QPointF(0,0))
            if pt.y()<sp.y()+8 or pt.y()>sp.y()+scroll.height()-8:
                scroll.setProperty('contentY',max(0,min(scroll.property('contentHeight')-scroll.height(),scroll.property('contentY')+pt.y()-sp.y()-scroll.height()/2)));QTest.qWait(180)
                pt=item.mapToScene(QPointF(item.width()/2,item.height()/2))
        assert 0<=pt.x()<view.width() and 0<=pt.y()<view.height(),(name,pt)
        QTest.mouseClick(view,Qt.LeftButton,Qt.NoModifier,QPoint(round(pt.x()),round(pt.y())));QTest.qWait(200)
    def shot(name):
        QTest.qWait(200);im=view.grabWindow();assert not im.isNull();assert im.save(str(out/(name+'.png')))
    shot('01-welcome');click('nextGuide');shot('02-outfit-guide');click('nextGuide');shot('03-privacy-guide');click('nextGuide');assert settings()['onboarding_seen']
    def fitting_visible_at_top():
        scroll=find('contentScroll')
        stage=find('fittingStage')
        inventory=find('inventoryGrid')
        sp=scroll.mapToScene(QPointF(0,0));p=stage.mapToScene(QPointF(0,0))
        assert sp.y()<=p.y()<sp.y()+scroll.height(),(p,sp)
        assert p.y()<inventory.mapToScene(QPointF(0,0)).y()
    fitting_visible_at_top()
    for item in ('crown','glasses','scarf','headphones'):click('item-'+item)
    assert settings()['outfit']=={'head':'crown','face':'glasses','neck':'scarf','audio':'headphones'}
    click('tab-Behaviour');click('tab-Wardrobe');fitting_visible_at_top()
    for key in ('head','face','neck','audio'):
        item=find('equipped-'+key)
        assert item.width()>0
    shot('04-wardrobe')
    for mode in ('Walk','Jump','Fall','Climb','Sleep','Dance','Work'):
        click('preview-'+mode);assert panel().property('previewMode')==mode
        frames=[]
        for _ in range(28):
            QTest.qWait(85);im=view.grabWindow().convertToFormat(QImage.Format.Format_RGBA8888)
            frames.append(Image.frombytes('RGBA',(im.width(),im.height()),bytes(im.bits())).convert('RGB'))
        frames[0].save(out/('preview-'+mode.lower()+'.gif'),save_all=True,append_images=frames[1:],duration=85,loop=0)
    click('preview-Idle');click('item-cap');assert settings()['outfit']['head']=='cap'
    click('tab-Behaviour');shot('05-behaviour')
    for key in ('music','work','cursor','companion','ocr','terminal','battery','sounds','performance'):
        before=settings()[key];click('setting-'+key);assert settings()[key]!=before,key
    click('tab-Displays');click('setting-follow_monitor');assert settings()['follow_monitor'];shot('06-displays')
    click('tab-Appearance')
    for effects in ('performance','balanced','ultra'):
        click('effects-'+effects);assert settings()['effects']==effects;click('tab-Wardrobe');shot('effects-'+effects);click('tab-Appearance')
    for accent in ('ice','mint','rose','violet','gold'):
        click('accent-'+accent);assert settings()['accent']==accent
    for theme in ('light','oled','dark'):
        click('theme-'+theme);assert settings()['ui_theme']==theme;click('tab-Wardrobe');shot('theme-'+theme);click('tab-Appearance')
    shot('07-appearance');click('tab-Wardrobe');view.resize(440,560);QTest.qWait(250);shot('08-compact');click('clearOutfit');assert settings()['outfit']=={}
    click('closeButton');view.close()
errors=[s for s in messages if any(k in s for k in ('ReferenceError','TypeError','Binding loop','Cannot assign','Unable to assign','Cannot anchor','Cannot open:','Error loading','QML Image: Cannot open','is not a type','Required property'))]
assert not errors,errors
print('PASS actual QML panel interaction, fitting alignment, navigation reset and rendered previews')
