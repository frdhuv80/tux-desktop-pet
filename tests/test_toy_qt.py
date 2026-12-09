"""Render the actual toy hit region and exercise Qt input; no compositor claim."""
import os,re,tempfile
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('QT_QUICK_BACKEND','software')
from pathlib import Path
from PySide6.QtCore import QUrl,QPoint,Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView
from PySide6.QtTest import QTest
root=Path(__file__).resolve().parents[1]
shell=(root/'shell.qml').read_text()
hover=re.search(r' readonly property bool ballHovered:[^\n]+',shell).group()
remove=re.search(r' function removeHoveredBall\(\) \{[\s\S]*?\n \}',shell).group()
toy=shell[shell.index(' Item {id:toyHit;'):shell.index(' Item {id:menuMask;')]
app=QGuiApplication([])
with tempfile.TemporaryDirectory(prefix='tux-toy-qt-') as d:
    p=Path(d);(p/'frames').symlink_to(root/'frames',target_is_directory=True)
    (p/'toy.qml').write_text('''import QtQuick
Item {
 id:win
 width:240;height:200
 property string toyKind:"ball"
 property string toyId:"1"
 property bool menuOpen:false
 property bool carrying:false
 property bool toyHeld:false
 property bool huntFlight:true
 property int huntAttempts:2
 property string reach:"give"
 property real toyX:100
 property real toyY:90
 property real toyFloor:185
 property real toyVx:0
 property real toyVy:0
 property real toyAge:0
 property real pickupDelay:0
 '''+hover+'\n'+remove+'\n'+toy+'\n}')
    view=QQuickView();view.setSource(QUrl.fromLocalFile(str(p/'toy.qml')))
    assert view.status()==QQuickView.Ready,[e.toString() for e in view.errors()]
    view.resize(240,200);view.show();view.requestActivate();QTest.qWait(200)
    obj=view.rootObject()
    QTest.mouseMove(view,QPoint(10,10));QTest.qWait(100)
    QTest.mouseMove(view,QPoint(100,90));QTest.qWait(150)
    assert obj.property('ballHovered'), 'actual toy MouseArea did not receive hover'
    QTest.keyClick(view,Qt.Key_Delete);QTest.qWait(100)
    assert obj.property('toyKind')=='', 'Qt Delete did not remove hovered ball'
    assert not obj.property('huntFlight') and not obj.property('toyHeld')
    obj.setProperty('toyKind','fish');obj.setProperty('toyId','2')
    QTest.mouseMove(view,QPoint(10,10));QTest.mouseMove(view,QPoint(100,90));QTest.qWait(100)
    QTest.keyClick(view,Qt.Key_Delete);assert obj.property('toyKind')=='fish'
    obj.setProperty('toyKind','ball');obj.setProperty('toyId','3')
    QTest.mouseMove(view,QPoint(10,10));QTest.mouseMove(view,QPoint(100,90));QTest.qWait(100)
    QTest.mousePress(view,Qt.LeftButton,Qt.NoModifier,QPoint(100,90))
    assert obj.property('toyHeld')
    obj.setProperty('toyId','4');obj.setProperty('toyKind','fish');obj.setProperty('toyHeld',False);obj.setProperty('toyVx',123);obj.setProperty('pickupDelay',0.4)
    QTest.mouseRelease(view,Qt.LeftButton,Qt.NoModifier,QPoint(100,90))
    assert obj.property('toyVx')==123 and abs(obj.property('pickupDelay')-0.4)<1e-6
    view.close()
print('PASS actual Qt toy hover, Delete, fish isolation and stale release event (no Wayland focus claim)')
