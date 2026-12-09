import Quickshell
import QtQuick
import QtQuick.Window
import QtQuick.Controls as C
import QtQuick.Layouts
import "wardrobe.js" as Wardrobe
import "anatomy_debug.js" as Anatomy

// Explicit developer-only window; not loaded by the normal desktop shell.
ShellRoot {
    Window {
        id: win
        width: 850; height: 650; minimumWidth: 720; minimumHeight: 600
        visible: true; title: "Tux — anatomical calibration"; color: "#191c21"
        onClosing: Qt.quit()
        property var groups: Object.keys(Anatomy.groups)
        property var sequence: Anatomy.groups[group.currentText] || []
        property string frameName: sequence.length ? sequence[Math.min(Math.round(frame.value), sequence.length-1)] : "idle0"
        property var outfit: ({head:"crown",face:"glasses",neck:"scarf",audio:"headphones"})
        property var order: ["neck","face","audio","head"]
        property bool reflected: mirror.checked
        property int pixelScale: nativeSize.checked ? 1 : 2
        property var landmark: Anatomy.frames[frameName]
        readonly property var reaction: frameName.match(/^(laugh|victory)-30-([0-9]{3})$/)
        function step(delta) { frame.value=Math.max(0,Math.min(sequence.length-1,Math.round(frame.value)+delta)) }
        onFrameNameChanged: if(marks)marks.requestPaint()
        onReflectedChanged: if(marks)marks.requestPaint()
        onPixelScaleChanged: if(marks)marks.requestPaint()
        onOutfitChanged: if(marks)marks.requestPaint()
        RowLayout {
            anchors.fill: parent; anchors.margins: 18; spacing: 18
            ColumnLayout {
                Layout.fillHeight: true; Layout.fillWidth:true
                Rectangle {
                    Layout.fillWidth: true; Layout.fillHeight: true; color:"#34383f"; radius:8; clip:true
                    Item {
                        id: stage; width:192*win.pixelScale;height:width;anchors.centerIn:parent
                        Item {
                            id: base; x:32*win.pixelScale;y:x;width:128*win.pixelScale;height:width
                            Item {
                                anchors.fill:parent;clip:true
                                Image {
                                    visible:win.reaction===null;anchors.fill:parent
                                    source: visible?((win.frameName.startsWith("dance-")||win.frameName.startsWith("work-"))?"art/":"frames/")+win.frameName+".png":""
                                    smooth:false;mirror:win.reflected
                                }
                                Item {
                                    anchors.fill:parent;visible:win.reaction!==null
                                    transform: Scale {origin.x:64*win.pixelScale;origin.y:64*win.pixelScale;xScale:win.reflected?-1:1}
                                    Image {
                                        visible:parent.visible;source:visible?"frames/"+win.reaction[1]+"-30.png":""
                                        width:1280*win.pixelScale;height:(win.reaction&&win.reaction[1]==="laugh"?1920:1280)*win.pixelScale
                                        x:visible?-(Number(win.reaction[2])%10)*128*win.pixelScale:0
                                        y:visible?-Math.floor(Number(win.reaction[2])/10)*128*win.pixelScale:0
                                        cache:false;smooth:false
                                    }
                                }
                            }
                            Repeater {
                                model:win.order
                                WardrobeOverlay { required property string modelData;raw:win.frameName+".png";itemKey:win.outfit[modelData]||"";baseSize:128*win.pixelScale;flipped:win.reflected }
                            }
                        }
                        Canvas {
                            id:marks;anchors.fill:parent;visible:showMarks.checked
                            onVisibleChanged:requestPaint()
                            onPaint:{
                                var c=getContext("2d");c.clearRect(0,0,width,height)
                                var p=win.landmark;if(!p)return
                                function xy(v){return [win.pixelScale*(32+(win.reflected?128-v[0]:v[0])),win.pixelScale*(32+v[1])]}
                                function point(v,color,label){var a=xy(v);c.strokeStyle=color;c.fillStyle=color;c.lineWidth=1.5;c.beginPath();c.moveTo(a[0]-5,a[1]);c.lineTo(a[0]+5,a[1]);c.moveTo(a[0],a[1]-5);c.lineTo(a[0],a[1]+5);c.stroke();if(label)c.fillText(label,a[0]+7,a[1]-4)}
                                function line(a,b,color){a=xy(a);b=xy(b);c.strokeStyle=color;c.lineWidth=1;c.beginPath();c.moveTo(a[0],a[1]);c.lineTo(b[0],b[1]);c.stroke()}
                                function axis(v,w,color){var r=p.tilt*Math.PI/180;var dx=Math.cos(r)*w/2;var dy=Math.sin(r)*w/2;line([v[0]-dx,v[1]-dy],[v[0]+dx,v[1]+dy],color)}
                                c.font="11px sans-serif";point(p.head,"#ffdf55","head");axis(p.seat,p.head_width,"#ffdf55");point(p.seat,"#ffdf55","seat");axis(p.neck,p.neck_width,"#ff79c0");point(p.neck,"#ff79c0","neck");point(p.body,"#92ee83","body")
                                p.eyes.forEach(function(q){point(q,"#6be8ff","eye")});p.ears.forEach(function(q){point(q,"#93a8ff","ear")})
                                var data=Anatomy.layers[win.frameName]||{};var colors={head:"#ffdf55",face:"#6be8ff",neck:"#ff79c0",audio:"#93a8ff"}
                                win.order.forEach(function(slot){var key=win.outfit[slot];var d=data[key];if(!d)return;var b=d[0],a=xy([b[0],b[1]]),z=xy([b[2],b[3]]);c.strokeStyle=colors[slot];c.strokeRect(Math.min(a[0],z[0]),a[1],Math.abs(z[0]-a[0]),z[1]-a[1]);d[1].forEach(function(q){point(q,colors[slot],"+")})})
                            }
                        }
                    }
                }
                C.Label {text:win.frameName+"   |   "+(Math.round(frame.value)+1)+" / "+win.sequence.length+"   |   "+(win.landmark?win.landmark.source:"");color:"white";Layout.fillWidth:true;wrapMode:Text.Wrap}
                RowLayout {
                    C.Button{text:"◀";onClicked:win.step(-1)}
                    C.Slider{id:frame;Layout.fillWidth:true;from:0;to:Math.max(0,win.sequence.length-1);stepSize:1;snapMode:C.Slider.SnapAlways}
                    C.Button{text:"▶";onClicked:win.step(1)}
                }
            }
            ColumnLayout {
                Layout.preferredWidth:240; Layout.fillHeight:true
                C.Label{text:"DEVELOPER MODE";color:"#efc75a";font.bold:true}
                C.ComboBox{id:group;Layout.fillWidth:true;model:win.groups;onActivated:frame.value=0}
                C.CheckBox{id:mirror;text:"Mirror frame"}
                C.CheckBox{id:nativeSize;text:"Native 128 px";checked:true}
                C.CheckBox{id:showMarks;text:"Anatomical landmarks / bounds";checked:true}
                C.Label {text:win.landmark ? "Head: "+win.landmark.head.map(x=>Number(x).toFixed(1)).join(", ")+"\nSeat: "+win.landmark.seat.map(x=>Number(x).toFixed(1)).join(", ")+"\nHead width: "+Number(win.landmark.head_width).toFixed(1)+" px · tilt "+win.landmark.tilt+"°" : "";color:"white";wrapMode:Text.Wrap;Layout.fillWidth:true}
                C.CheckBox{id:play;text:"Play at 12 fps"}
                Timer{running:play.checked;interval:83;repeat:true;onTriggered:frame.value=(Math.round(frame.value)+1)%Math.max(1,win.sequence.length)}
                Repeater {
                    model:["head","face","neck","audio"]
                    ColumnLayout {
                        id:slotRow
                        required property string modelData
                        Layout.fillWidth:true
                        C.Label{text:modelData;color:"white"}
                        C.ComboBox {
                            Layout.fillWidth:true
                            model:[""].concat(Wardrobe.items.filter(x=>Wardrobe.slotFor(x.key)===slotRow.modelData).map(x=>x.key))
                            Component.onCompleted:currentIndex=Math.max(0,find(win.outfit[slotRow.modelData]))
                            onActivated:{var v=Object.assign({},win.outfit);v[slotRow.modelData]=currentText;win.outfit=v}
                        }
                    }
                }
                Item {Layout.fillHeight:true}
                C.Label {text:"Native 128 px / enlarged preview. No settings or pet state are changed.";color:"#b8bec8";wrapMode:Text.Wrap;Layout.fillWidth:true}
            }
        }
    }
}
