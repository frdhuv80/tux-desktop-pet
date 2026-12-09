import QtQuick
import QtQuick.Controls as C
import QtQuick.Layouts
import "wardrobe.js" as Wardrobe

// The panel has no compositor dependencies; the desktop shell supplies its controller.
Rectangle {
    id: panel
    required property var controller
    property string page: "Wardrobe"
    property string category: "All"
    property string searchQuery: ""
    property string presetName: ""
    property int guideStep: 0
    property bool manualGuide: false
    property string previewMode: "Idle"
    property int tick: 0
    property real previewEpoch: Date.now()
    property real previewTime: 0
    property int reactionTicks: 0
    property string reactionText: ""
    readonly property var prefs: controller.lifeSettings
    readonly property string theme: prefs.ui_theme || "dark"
    readonly property bool light: theme === "light"
    readonly property bool oled: theme === "oled"
    readonly property string effects: prefs.effects || "balanced"
    readonly property bool effectsOff: effects === "performance"
    readonly property bool ultra: effects === "ultra" && !light && !oled
    readonly property int motionDuration: effectsOff ? 0 : 140
    readonly property var accentPalette: ({gold:["#edc078","#8c5200"],ice:["#93cfff","#005d91"],mint:["#8ddbb5","#006b48"],rose:["#f3a7bc","#9c3555"],violet:["#c8b6fa","#67479c"]})
    readonly property var accentPair: accentPalette[prefs.accent || "gold"] || accentPalette.gold
    readonly property color surface: light ? "#f6f5f2" : oled || effectsOff ? "#000000" : ultra ? "#dd080809" : "#ef09090b"
    readonly property color well: light ? "#eceae5" : oled ? "#0c0c0d" : "#a817171b"
    readonly property color line: light ? "#d7d5ce" : "#38383d"
    readonly property color ink: light ? "#22282a" : "#f8f8fa"
    readonly property color muted: light ? "#586260" : "#b8b8c0"
    readonly property color accent: light ? accentPair[1] : accentPair[0]
    readonly property color accentInk: light ? "#ffffff" : "#211708"
    readonly property color selectedFill: light ? Qt.rgba(accent.r,accent.g,accent.b,.13) : Qt.rgba(accent.r,accent.g,accent.b,.16)
    readonly property color hoverFill: light ? "#e9e7e2" : "#343438"
    readonly property bool compact: width < 780
    readonly property bool showGuide: controller.profileLoaded && (!prefs.onboarding_seen || manualGuide)
    readonly property var items: Wardrobe.items
    readonly property var filteredItems: items.filter(x => (category==="All" || x.cat===category) && (x.name+" "+x.key+" "+x.cat).toLowerCase().includes(searchQuery.trim().toLowerCase()))
    readonly property var presets: prefs.outfit_presets || []
    function savePreset() {
        var name=presetName.trim()
        if(!name || name.length>32 || /[\x00-\x1f\x7f]/.test(name))return
        var next=presets.slice();var i=next.findIndex(x=>x.name.toLowerCase()===name.toLowerCase())
        var entry={name:name,outfit:Object.assign({},prefs.outfit||{})}
        if(i>=0)next[i]=entry;else if(next.length<12)next.push(entry);else return
        controller.setLife("outfit_presets",next);presetName="";react("Outfit saved")
    }
    function removePreset(name) {controller.setLife("outfit_presets",presets.filter(x=>x.name!==name));react("Outfit removed")}
    function wearPreset(entry) {controller.setLife("outfit",Object.assign({},entry.outfit));react("Outfit applied")}
    readonly property var groups: [
        {title:"Play & company",rows:[
            {key:"music",name:"Dance to music",desc:"Four 10-second bursts per five minutes",icon:"music"},
            {key:"work",name:"Work together",desc:"Laptop animation while a terminal or editor is focused",icon:"terminal"},
            {key:"cursor",name:"Cursor interaction",desc:"Follow or avoid the pointer depending on mood",icon:"cursor"},
            {key:"companion",name:"Second penguin",desc:"A companion to keep Tux company",icon:"people"}]},
        {title:"System & privacy",rows:[
            {key:"ocr",name:"Game recognition",desc:"Local game-window capture and OCR. No uploads.",icon:"scan"},
            {key:"terminal",name:"Terminal reactions",desc:"React to explicitly reported command results",icon:"terminal"},
            {key:"battery",name:"Battery reactions",desc:"React to battery level and charging",icon:"battery"},
            {key:"sounds",name:"Sounds",desc:"Optional desktop sound effects",icon:"music"},
            {key:"performance",name:"Performance mode",desc:"Reduce optional effects and background polling",icon:"speed"}]}
    ]
    color: surface
    radius: 22
    border.width: 1
    border.color: light ? line : "#59595f"
    clip: true
    focus: visible
    onVisibleChanged: if(visible){previewEpoch=Date.now();previewTime=0;tick=0}
    // Edge sheen only. This is a transparency fallback, not compositor blur.
    Rectangle {
        anchors.fill: parent; anchors.margins: 2; radius: 20
        visible: !panel.effectsOff && !panel.light && !panel.oled
        color: "transparent"; border.width: 1; border.color: "#26ffffff"
    }
    Keys.onEscapePressed: { if(panel.showGuide && panel.manualGuide)panel.manualGuide=false;else panel.controller.menuOpen=false }

    function itemName(key) {
        var item=items.find(x=>x.key===key)
        return item?item.name:"Empty"
    }
    function react(message) {
        reactionText=message
        reactionTicks=12
    }
    function finishGuide() {
        manualGuide=false
        controller.setLife("onboarding_seen",true)
    }
    function openGuide() {guideStep=0;manualGuide=true}
    function selectItem(key) {
        if(!controller.profileLoaded)return
        var was=controller.equipped(key)
        controller.chooseAccessory(key)
        react(key==="none"?"Fresh start":was?"Off it goes!":"Looking good.")
    }
    function setting(key,value) {
        controller.setLife(key,value)
        react("Got it.")
    }
    function reset() {
        page="Wardrobe";category="All";searchQuery="";presetName="";guideStep=0;manualGuide=false
        previewMode="Idle";tick=0;previewEpoch=Date.now();previewTime=0;reactionTicks=0
    }
    function setPreview(mode) {previewMode=mode;previewEpoch=Date.now();previewTime=0;tick=0}
    function rawPreview() {
        var t=previewTime
        if(reactionTicks>8 && previewMode==="Idle")return "frames/blink"+(12-reactionTicks)%4+".png"
        if(previewMode==="Sleep")return "frames/sleep"+Math.min(4,Math.floor(t*2))+".png"
        if(previewMode==="Climb")return "frames/climb"+Math.floor(t*5)%8+".png"
        if(previewMode==="Jump")return "frames/jump"+Math.floor(t*10)%6+".png"
        if(previewMode==="Fall")return "frames/fall"+Math.floor(t*9)%4+".png"
        if(previewMode==="Walk")return "frames/walk"+Math.floor(t*65/51*7)%7+".png"
        if(previewMode==="Run")return "frames/run"+[0,1,2,4,5,6][Math.floor(t*240/120*6)%6]+".png"
        if(previewMode==="Fly")return "frames/fly"+Math.floor(t*9)%8+".png"
        if(previewMode==="Dance")return "art/dance-"+("0"+Math.floor(t*24)%48).slice(-2)+".png"
        if(previewMode==="Work")return "art/work-"+("0"+Math.floor(t*24)%36).slice(-2)+".png"
        if(previewMode==="Laugh" || previewMode==="Victory")return "frames/"+(previewMode==="Laugh"?"laugh-30-":"victory-30-")+("00"+Math.floor(t*30)%(previewMode==="Laugh"?150:94)).slice(-3)+".png"
        return "frames/idle"+Math.floor(t*3)%8+".png"
    }
    Timer {
        running:panel.visible && controller.profileLoaded && (panel.page==="Wardrobe" || panel.showGuide || panel.reactionTicks>0)
        interval:panel.effectsOff?100:33
        repeat:true
        onTriggered:{panel.previewTime=Math.max(0,(Date.now()-panel.previewEpoch)/1000);panel.tick=(panel.tick+1)%20160;if(panel.reactionTicks>0 && panel.tick%3===0)panel.reactionTicks--}
    }

    // Lightweight, original line icons. No font-dependent emoji or extra image packs.
    component Glyph: Canvas {
        id: icon
        property string kind: ""
        property color tint: panel.muted
        width:18;height:18
        onTintChanged:requestPaint()
        onKindChanged:requestPaint()
        onPaint:{
            var c=getContext("2d");c.clearRect(0,0,width,height);c.save();c.scale(width/24,height/24)
            c.strokeStyle=tint;c.fillStyle=tint;c.lineWidth=1.65;c.lineCap="round";c.lineJoin="round"
            function path(points){c.beginPath();c.moveTo(points[0][0],points[0][1]);for(var i=1;i<points.length;i++)c.lineTo(points[i][0],points[i][1]);c.stroke()}
            function box(x,y,w,h){c.strokeRect(x,y,w,h)}
            function circle(x,y,r){c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.stroke()}
            switch(kind){
            case "wardrobe":path([[12,4],[12,7],[3,15],[3,18],[21,18],[21,15],[12,7]]);c.beginPath();c.arc(12,4,2,Math.PI,0);c.stroke();break
            case "behaviour":for(var y=5;y<=19;y+=7)path([[3,y],[21,y]]);circle(8,5,2);circle(16,12,2);circle(10,19,2);break
            case "display":box(3,4,18,13);path([[12,17],[12,21],[7,21],[17,21]]);break
            case "theme":circle(12,12,5);for(var a=0;a<8;a++){var t=a*Math.PI/4;path([[12+8*Math.cos(t),12+8*Math.sin(t)],[12+10*Math.cos(t),12+10*Math.sin(t)]])}break
            case "help":circle(12,12,9);path([[9,8],[10,6],[14,6],[16,8],[16,10],[12,13],[12,15]]);circle(12,18,.5);break
            case "close":path([[6,6],[18,18]]);path([[18,6],[6,18]]);break
            case "check":path([[5,12],[10,17],[20,6]]);break
            case "clear":path([[4,6],[20,6],[18,20],[6,20],[4,6]]);path([[9,6],[9,3],[15,3],[15,6]]);break
            case "music":path([[9,17],[9,5],[19,3],[19,15]]);circle(6,18,3);circle(16,16,3);break
            case "terminal":box(3,5,18,14);path([[6,9],[10,12],[6,15]]);path([[13,15],[18,15]]);break
            case "cursor":path([[5,3],[19,13],[13,14],[16,20],[13,21],[10,15],[5,19],[5,3]]);break
            case "snow":path([[12,3],[12,21]]);path([[4,7],[20,17]]);path([[4,17],[20,7]]);break
            case "fish":path([[4,12],[8,7],[14,7],[20,4],[20,20],[14,17],[8,17],[4,12]]);circle(8,12,1);break
            case "people":circle(8,7,3);circle(17,8,2.5);path([[2,20],[2,16],[5,13],[11,13],[14,16],[14,20]]);path([[16,13],[19,13],[22,16],[22,20]]);break
            case "scan":path([[3,9],[3,3],[9,3]]);path([[15,3],[21,3],[21,9]]);path([[3,15],[3,21],[9,21]]);path([[15,21],[21,21],[21,15]]);path([[6,12],[18,12]]);break
            case "battery":box(2,7,17,10);path([[20,10],[22,10],[22,14],[20,14]]);path([[6,12],[15,12]]);break
            case "speed":c.beginPath();c.arc(12,14,9,Math.PI,2*Math.PI);c.stroke();path([[12,14],[17,8]]);break
            default:circle(12,12,4)
            }
            c.restore()
        }
    }
    component Label: Text {
        color:panel.ink
        font.pixelSize:13
        renderType:Text.QtRendering
    }
    component Button: C.AbstractButton {
        id: control
        property string glyph: ""
        property bool selected: false
        property bool primary: false
        property bool quiet: false
        property string tip: text
        C.ToolTip.visible: hovered && tip !== "" && !panel.effectsOff
        C.ToolTip.text: tip
        C.ToolTip.delay: 650
        scale: down && !panel.effectsOff ? .97 : 1
        Behavior on scale { NumberAnimation { duration: panel.motionDuration; easing.type: Easing.OutCubic } }
        opacity: enabled ? 1 : .45
        implicitWidth: Math.max(34,buttonRow.implicitWidth+20)
        implicitHeight: 34
        leftPadding:10;rightPadding:10;topPadding:4;bottomPadding:4
        hoverEnabled:true
        focusPolicy:Qt.StrongFocus
        Accessible.name:text
        background:Rectangle{
            radius:10
            color:control.primary?panel.accent:control.down?panel.line:control.selected?panel.selectedFill:control.hovered?panel.hoverFill:control.quiet?"transparent":panel.well
            border.width:control.activeFocus?1:0;border.color:panel.accent
            Behavior on color{ColorAnimation{duration:panel.motionDuration}}
            Rectangle {
                anchors.top:parent.top; anchors.topMargin:1; height:1; radius:1
                x:Math.max(6,Math.min(parent.width-width-6,glint.point.position.x-width/2)); width:Math.min(44,Math.max(0,parent.width-12))
                visible:panel.ultra && control.hovered && !control.primary
                color:"#78ffffff"
                Behavior on x { NumberAnimation { duration: 100 } }
            }
        }
        HoverHandler { id:glint; enabled:panel.ultra }
        contentItem:RowLayout {
            id:buttonRow;spacing:7;clip:true
            Glyph {visible:control.glyph!=="";kind:control.glyph;tint:control.primary?panel.accentInk:control.selected?panel.accent:panel.muted;Layout.preferredWidth:16;Layout.preferredHeight:16}
            Label {visible:control.text!=="";text:control.text;color:control.primary?panel.accentInk:control.selected?panel.accent:panel.ink;font.pixelSize:12;font.weight:control.selected||control.primary?Font.DemiBold:Font.Normal;Layout.alignment:Qt.AlignVCenter;Layout.fillWidth:true;Layout.minimumWidth:0;elide:Text.ElideRight}
        }
    }
    component Preview: Item {
        id: view
        property string raw:"frames/idle0.png"
        property var outfit: panel.prefs.outfit || ({})
        property bool pixelPerfect:true
        readonly property var reaction: view.raw.match(/(?:^|\/)(laugh|victory)-30-([0-9]{3})\.png$/)
        Item {
            anchors.fill:parent;clip:true
            Image {
                visible:view.reaction===null
                anchors.fill:parent;source:visible?view.raw:"";fillMode:Image.PreserveAspectFit;smooth:!view.pixelPerfect;cache:true
            }
            Image {
                visible:view.reaction!==null
                source:visible?"frames/"+view.reaction[1]+"-30.png":""
                width:view.width*10;height:view.height*(view.reaction && view.reaction[1]==="laugh"?15:10)
                x:visible?-(Number(view.reaction[2])%10)*view.width:0
                y:visible?-Math.floor(Number(view.reaction[2])/10)*view.height:0
                smooth:!view.pixelPerfect;cache:false
            }
        }
        Repeater {
            model:panel.controller.outfitOrder
            WardrobeOverlay {
                required property string modelData
                baseSize:view.width
                raw:view.visible?view.raw:""
                itemKey:view.outfit[modelData]
                smoothRendering:!view.pixelPerfect
            }
        }
    }
    component ToggleRow: C.AbstractButton {
        id: toggle
        required property var entry
        checkable:true
        checked:!!panel.prefs[entry.key]
        hoverEnabled:true
        focusPolicy:Qt.StrongFocus
        implicitHeight:Math.max(54,rowText.implicitHeight+16)
        leftPadding:8;rightPadding:8;topPadding:6;bottomPadding:6
        Accessible.name:entry.name
        Accessible.description:entry.desc
        onClicked:panel.setting(entry.key,!panel.prefs[entry.key])
        background:Rectangle {
            radius:5;color:toggle.hovered||toggle.activeFocus?panel.hoverFill:"transparent"
            Rectangle{anchors.bottom:parent.bottom;height:1;width:parent.width;color:panel.line}
        }
        contentItem:RowLayout{
            spacing:12
            Glyph{kind:toggle.entry.icon;Layout.preferredWidth:18;Layout.preferredHeight:18}
            ColumnLayout{
                id:rowText;Layout.fillWidth:true;spacing:4
                Label{text:toggle.entry.name;font.weight:Font.DemiBold;Layout.fillWidth:true;wrapMode:Text.Wrap}
                Label{text:toggle.entry.desc;color:panel.muted;font.pixelSize:12;Layout.fillWidth:true;wrapMode:Text.Wrap}
            }
            Rectangle{
                Layout.preferredWidth:36;Layout.preferredHeight:20;radius:10
                color:panel.prefs[toggle.entry.key]?panel.accent:panel.line
                Rectangle{width:14;height:14;radius:7;y:3;x:panel.prefs[toggle.entry.key]?19:3;color:panel.prefs[toggle.entry.key]?panel.accentInk:panel.muted;Behavior on x{NumberAnimation{duration:panel.motionDuration;easing.type:Easing.OutCubic}}}
            }
        }
    }
    // The transparent compositor overlay must not forward panel clicks to windows below.
    MouseArea{anchors.fill:parent;acceptedButtons:Qt.AllButtons}

    ColumnLayout {
        visible:!panel.showGuide
        anchors.fill:parent;anchors.margins:1;spacing:0
        RowLayout {
            Layout.fillWidth:true;Layout.preferredHeight:58;Layout.leftMargin:16;Layout.rightMargin:12;spacing:10
            Image{source:panel.reactionTicks>8?"frames/blink"+(12-panel.reactionTicks)%4+".png":"frames/idle0.png";Layout.preferredWidth:32;Layout.preferredHeight:32;fillMode:Image.PreserveAspectFit;smooth:true}
            Label{text:"Tux Desktop Pet";font.pixelSize:15;font.weight:Font.DemiBold}
            Label{text:"STUDIO / 1.3.5";color:panel.muted;font.pixelSize:11;visible:panel.width>390}
            Item{Layout.fillWidth:true}
            Label{text:panel.reactionTicks>0?panel.reactionText:"SUPER  ALT  A";color:panel.reactionTicks>0?panel.accent:panel.muted;font.pixelSize:11;visible:panel.width>600}
            Button{objectName:"helpButton";glyph:"help";tip:"Quick guide";quiet:true;implicitWidth:34;Accessible.name:"Quick guide";onClicked:panel.openGuide()}
            Button{objectName:"closeButton";glyph:"close";tip:"Close panel";quiet:true;implicitWidth:34;Accessible.name:"Close panel";onClicked:panel.controller.menuOpen=false}
        }
        Rectangle{Layout.fillWidth:true;height:1;color:panel.line}
        Item {
            Layout.fillWidth:true; Layout.fillHeight:true; Layout.minimumWidth:0
            ColumnLayout {
                id:wideNav
                visible:!panel.compact
                x:10; width:146; anchors.top:parent.top; anchors.topMargin:14; anchors.bottom:parent.bottom; spacing:5
                Label {text:"STUDIO"; color:panel.muted; font.pixelSize:10; font.letterSpacing:1.4; Layout.leftMargin:8; Layout.bottomMargin:8}
                Repeater {
                    model:[{name:"Wardrobe",icon:"wardrobe"},{name:"Behaviour",icon:"behaviour"},{name:"Displays",icon:"display"},{name:"Appearance",icon:"theme"}]
                    Button {required property var modelData; Layout.fillWidth:true; implicitHeight:40; objectName:panel.compact?"wide-"+modelData.name:"tab-"+modelData.name; text:modelData.name; glyph:modelData.icon; selected:panel.page===modelData.name; quiet:true; onClicked:panel.page=modelData.name}
                }
                Item {Layout.fillHeight:true}
                Label {text:panel.effectsOff?"Performance":panel.ultra?"Ultra Glass":"Balanced"; color:panel.muted; font.pixelSize:11; Layout.leftMargin:8; Layout.bottomMargin:12}
            }
            Rectangle {visible:!panel.compact; x:164; width:1; height:parent.height; color:panel.line}
            ColumnLayout {
                x:panel.compact?0:165; width:Math.max(0,parent.width-x); height:parent.height; spacing:0
        Flickable {
            id:nav
            visible:panel.compact
            Layout.fillWidth:true;Layout.preferredHeight:46;clip:true
            contentWidth:navRow.implicitWidth+24;contentHeight:height
            flickableDirection:Flickable.HorizontalFlick
            RowLayout{
                id:navRow;x:12;anchors.verticalCenter:parent.verticalCenter;spacing:4
                Repeater{
                    model:[{name:"Wardrobe",icon:"wardrobe"},{name:"Behaviour",icon:"behaviour"},{name:"Displays",icon:"display"},{name:"Appearance",icon:"theme"}]
                    Button{
                        required property var modelData
                        objectName:panel.compact?"tab-"+modelData.name:"narrow-"+modelData.name
                        text:modelData.name;glyph:modelData.icon;selected:panel.page===modelData.name;quiet:true
                        onClicked:panel.page=modelData.name
                    }
                }
            }
        }
        Rectangle{Layout.fillWidth:true;height:1;color:panel.line}
        Flickable {
            id:scroll
            objectName:"contentScroll"
            Layout.fillWidth:true;Layout.fillHeight:true;Layout.minimumWidth:0
            clip:true;contentWidth:width;contentHeight:(panel.page==="Wardrobe"?body.implicitHeight:otherBody.implicitHeight)+32
            boundsBehavior:Flickable.StopAtBounds
            onHeightChanged:contentY=Math.min(contentY,Math.max(0,contentHeight-height))
            C.ScrollBar.vertical:C.ScrollBar{policy:C.ScrollBar.AsNeeded}
            ColumnLayout {
                id:body;x:16;y:16;width:Math.max(0,scroll.width-32);spacing:14
                visible:panel.page==="Wardrobe"&&!panel.showGuide
                RowLayout {
                    Layout.fillWidth:true
                    ColumnLayout{spacing:3;Layout.fillWidth:true
                        Label{text:"Wardrobe";font.pixelSize:23;font.weight:Font.DemiBold}
                        Label{text:"Your companion, your style.";color:panel.muted;font.pixelSize:12;Layout.fillWidth:true;wrapMode:Text.Wrap}
                    }
                    Button{objectName:"clearOutfit";text:"Clear";glyph:"clear";quiet:true;enabled:controller.profileLoaded&&Object.keys(panel.prefs.outfit||{}).length>0;opacity:enabled?1:.45;onClicked:panel.selectItem("none")}
                }
                GridLayout {
                    id: wardrobeGrid
                    Layout.fillWidth:true;Layout.minimumWidth:0
                    columns:panel.compact?1:2;columnSpacing:18;rowSpacing:18
                    ColumnLayout {
                        Layout.fillWidth:true;Layout.minimumWidth:0;Layout.preferredWidth:panel.compact?body.width:(body.width-18)*.43;Layout.maximumWidth:panel.compact?body.width:(body.width-18)*.43;Layout.alignment:Qt.AlignTop;spacing:8
                        Rectangle {
                            id:stage
                            objectName:"fittingStage"
                            Layout.fillWidth:true;Layout.preferredHeight:panel.compact?172:280
                            color:panel.well;radius:16;clip:true
                            Rectangle {
                                anchors.fill:parent; anchors.margins:1; radius:15; visible:!panel.effectsOff && !panel.light && !panel.oled
                                gradient:Gradient { GradientStop{position:0;color:"#282b30"} GradientStop{position:.48;color:"#101013"} GradientStop{position:1;color:"#070709"} }
                                opacity:panel.ultra ? .9 : .62
                            }
                            Rectangle{width:parent.width*.62;height:1;anchors.horizontalCenter:parent.horizontalCenter;y:parent.height-32;color:panel.line}
                            Preview{
                                objectName:"livePreview"
                                raw:panel.rawPreview()
                                width:!panel.compact && parent.width>=274 && parent.height>=268?216:Math.min(128,parent.width-18,parent.height-12)
                                pixelPerfect:true
                                height:width;anchors.horizontalCenter:parent.horizontalCenter;anchors.bottom:parent.bottom;anchors.bottomMargin:9
                            }
                            Label{anchors.left:parent.left;anchors.top:parent.top;anchors.margins:12;text:"FITTING ROOM";color:panel.muted;font.pixelSize:10;font.letterSpacing:1.1}
                            Label{anchors.right:parent.right;anchors.top:parent.top;anchors.margins:12;text:panel.reactionTicks>0?panel.reactionText:"Live";color:panel.accent;font.pixelSize:11}
                        }
                        Flow {
                            Layout.fillWidth:true;Layout.minimumWidth:0;Layout.preferredWidth:0;spacing:4
                            Repeater{
                                model:["Idle","Walk","Run","Jump","Fall","Fly","Climb","Sleep","Dance","Work","Laugh","Victory"]
                                Button{required property string modelData;objectName:"preview-"+modelData;text:modelData;selected:panel.previewMode===modelData;quiet:true;implicitHeight:28;onClicked:panel.setPreview(modelData)}
                            }
                        }
                        Label{text:"Equipped";font.weight:Font.DemiBold;Layout.topMargin:4;visible:!panel.compact}
                        Label{visible:panel.compact;Layout.fillWidth:true;text:"Equipped: "+(controller.outfitOrder.filter(s=>!!panel.prefs.outfit[s]).map(s=>panel.itemName(panel.prefs.outfit[s])).join(" · ")||"None");color:panel.muted;font.pixelSize:11;elide:Text.ElideRight}
                        GridLayout {
                            visible:!panel.compact;Layout.fillWidth:true;Layout.minimumWidth:0;columns:2;columnSpacing:5;rowSpacing:3
                            Repeater{
                                model:[{key:"head",name:"Head"},{key:"face",name:"Face"},{key:"neck",name:"Neck"},{key:"audio",name:"Audio"}]
                                Button{
                                    required property var modelData
                                    objectName:"equipped-"+modelData.key
                                    Layout.fillWidth:true;Layout.minimumWidth:0;Layout.preferredWidth:1
                                    text:modelData.name+": "+panel.itemName(panel.prefs.outfit[modelData.key]);tip:text
                                    glyph:panel.prefs.outfit[modelData.key]?"close":""
                                    quiet:true;enabled:!!panel.prefs.outfit[modelData.key]
                                    onClicked:panel.selectItem(panel.prefs.outfit[modelData.key])
                                }
                            }
                        }
                        Label{text:"Saved outfits";font.weight:Font.DemiBold;Layout.topMargin:6}
                        RowLayout {
                            Layout.fillWidth:true;spacing:5
                            C.TextField {
                                objectName:"presetName";Layout.fillWidth:true;Layout.minimumWidth:0
                                placeholderText:"Name this outfit";maximumLength:32;text:panel.presetName;onTextEdited:panel.presetName=text
                                color:panel.ink;placeholderTextColor:panel.muted;font.pixelSize:12;selectByMouse:true
                                background:Rectangle{radius:9;color:panel.well;border.color:parent.activeFocus?panel.accent:panel.line}
                                onAccepted:panel.savePreset()
                            }
                            Button{objectName:"savePreset";text:"Save";enabled:panel.presetName.trim().length>0 && (panel.presets.length<12 || panel.presets.some(x=>x.name.toLowerCase()===panel.presetName.trim().toLowerCase()));onClicked:panel.savePreset()}
                        }
                        Label{visible:panel.presets.length===0;text:"Save a look and switch to it anytime.";color:panel.muted;font.pixelSize:11;wrapMode:Text.Wrap;Layout.fillWidth:true}
                        Repeater {
                            model:panel.presets
                            RowLayout {
                                required property var modelData
                                Layout.fillWidth:true;spacing:4
                                Button{objectName:"wearPreset-"+modelData.name;Layout.fillWidth:true;Layout.minimumWidth:0;text:modelData.name;selected:JSON.stringify(modelData.outfit)===JSON.stringify(panel.prefs.outfit);onClicked:panel.wearPreset(modelData)}
                                Button{objectName:"removePreset-"+modelData.name;text:"×";quiet:true;onClicked:panel.removePreset(modelData.name)}
                            }
                        }
                    }
                    ColumnLayout {
                        Layout.fillWidth:true;Layout.minimumWidth:0;Layout.preferredWidth:panel.compact?body.width:(body.width-18)*.57;Layout.maximumWidth:panel.compact?body.width:(body.width-18)*.57;Layout.alignment:Qt.AlignTop;spacing:10
                        RowLayout{
                            Layout.fillWidth:true
                            Label{text:"Inventory";font.pixelSize:16;font.weight:Font.DemiBold}
                            Item{Layout.fillWidth:true}
                            Label{text:panel.filteredItems.length+" / "+panel.items.length+" items";color:panel.muted;font.pixelSize:11}
                        }
                        C.TextField {
                            objectName:"wardrobeSearch";Layout.fillWidth:true;Layout.minimumWidth:0
                            placeholderText:"Search items…";text:panel.searchQuery;onTextEdited:panel.searchQuery=text
                            color:panel.ink;placeholderTextColor:panel.muted;selectByMouse:true;font.pixelSize:13
                            background:Rectangle{radius:10;color:panel.well;border.color:parent.activeFocus?panel.accent:panel.line}
                        }
                        Flow{
                            Layout.fillWidth:true;Layout.minimumWidth:0;Layout.preferredWidth:0;spacing:3
                            Repeater{
                                model:["All","Head","Face","Neck","Audio"]
                                Button{required property string modelData;objectName:"category-"+modelData;text:modelData;selected:panel.category===modelData;quiet:true;implicitHeight:28;onClicked:panel.category=modelData}
                            }
                        }
                        GridLayout{
                            id:inventory
                            objectName:"inventoryGrid"
                            Layout.fillWidth:true;Layout.minimumWidth:0
                            columns:Math.max(2,Math.min(3,Math.floor(width/95)))
                            columnSpacing:8;rowSpacing:8
                            Repeater{
                                model:panel.filteredItems
                                C.AbstractButton{
                                    id:tile
                                    required property var modelData
                                    readonly property bool worn:controller.equipped(modelData.key)
                                    objectName:"item-"+modelData.key
                                    Layout.fillWidth:true;Layout.minimumWidth:0;Layout.preferredHeight:92;Layout.preferredWidth:90
                                    hoverEnabled:true;focusPolicy:Qt.StrongFocus
                                    Accessible.name:modelData.name+(worn?", equipped":"")
                                    scale:down && !panel.effectsOff ? .96 : 1
                                    Behavior on scale {NumberAnimation{duration:panel.motionDuration}}
                                    C.ToolTip.visible:hovered && !panel.effectsOff
                                    C.ToolTip.text:modelData.name+(worn?" — click to remove":" — click to equip")
                                    C.ToolTip.delay:650
                                    onClicked:panel.selectItem(modelData.key)
                                    background:Rectangle{
                                        radius:12;color:tile.worn?panel.selectedFill:tile.down?panel.line:tile.hovered?panel.hoverFill:panel.well
                                        border.width:tile.activeFocus?1:0;border.color:panel.accent
                                        Behavior on color{ColorAnimation{duration:panel.motionDuration}}
                                    }
                                    contentItem:Item{
                                        Image{asynchronous:true;source:"art/icon-"+tile.modelData.key+".png";width:48;height:48;anchors.horizontalCenter:parent.horizontalCenter;y:3;fillMode:Image.PreserveAspectFit;smooth:true}
                                        Glyph{kind:"check";tint:panel.accent;visible:tile.worn;width:15;height:15;anchors.right:parent.right;anchors.top:parent.top;anchors.margins:4}
                                        Label{width:parent.width;text:tile.modelData.name;font.pixelSize:12;font.weight:Font.DemiBold;horizontalAlignment:Text.AlignHCenter;elide:Text.ElideRight;y:57}
                                        Label{width:parent.width;text:tile.modelData.slot;color:panel.muted;font.pixelSize:10;horizontalAlignment:Text.AlignHCenter;y:73}
                                    }
                                }
                            }
                        }
                        Label{visible:panel.filteredItems.length===0;text:"No items found";color:panel.muted;Layout.fillWidth:true;horizontalAlignment:Text.AlignHCenter}
                        Label{text:"One item per slot. Select an equipped item to remove it.";color:panel.muted;font.pixelSize:11;wrapMode:Text.Wrap;Layout.fillWidth:true}
                    }
                }
            }
            ColumnLayout {
                id:otherBody;x:16;y:16;width:Math.max(0,scroll.width-32);spacing:16
                visible:panel.page!=="Wardrobe"&&!panel.showGuide
                Label{text:panel.page;font.pixelSize:23;font.weight:Font.DemiBold}
                ColumnLayout{
                    visible:panel.page==="Behaviour";Layout.fillWidth:true;spacing:16
                    GridLayout {
                      Layout.fillWidth:true;columns:panel.compact?1:2;columnSpacing:22;rowSpacing:12
                      Repeater{
                        model:panel.groups
                        ColumnLayout{
                            id:groupSection
                            required property var modelData
                            Layout.fillWidth:true;Layout.preferredWidth:panel.compact?otherBody.width:(otherBody.width-22)/2;Layout.alignment:Qt.AlignTop;spacing:2
                            Label{text:modelData.title;color:panel.muted;font.pixelSize:12;font.weight:Font.DemiBold;Layout.bottomMargin:4}
                            Repeater{
                                model:groupSection.modelData.rows
                                ToggleRow{required property var modelData;entry:modelData;objectName:"setting-"+modelData.key;Layout.fillWidth:true}
                            }
                        }
                      }
                    }
                }
                ColumnLayout{
                    visible:panel.page==="Displays";Layout.fillWidth:true;spacing:8
                    Rectangle{
                        Layout.fillWidth:true;Layout.preferredHeight:130;radius:8;color:panel.well
                        ColumnLayout{anchors.centerIn:parent;spacing:8
                            Glyph{kind:"display";tint:panel.accent;Layout.preferredWidth:48;Layout.preferredHeight:48;Layout.alignment:Qt.AlignHCenter}
                            Label{text:controller.monitorName||"Default display";font.weight:Font.DemiBold;Layout.alignment:Qt.AlignHCenter}
                            Label{text:"Current display";color:panel.muted;font.pixelSize:11;Layout.alignment:Qt.AlignHCenter}
                        }
                    }
                    ToggleRow{entry:({key:"follow_monitor",name:"Follow across displays",desc:"Move to the display under the pointer when idle",icon:"display"});objectName:"setting-follow_monitor";Layout.fillWidth:true}
                }
                ColumnLayout{
                    visible:panel.page==="Appearance";Layout.fillWidth:true;spacing:12
                    Label{text:"Glass quality";font.weight:Font.DemiBold}
                    Flow { Layout.fillWidth:true; spacing:6
                        Repeater {model:[{key:"performance",name:"Performance"},{key:"balanced",name:"Balanced"},{key:"ultra",name:"Ultra Glass"}]
                            Button { required property var modelData; objectName:"effects-"+modelData.key; text:modelData.name; selected:panel.effects===modelData.key; onClicked:panel.setting("effects",modelData.key) }
                        }
                    }
                    Label{text:panel.effectsOff?"Opaque surfaces; no UI transitions or moving highlights.":panel.effects==="ultra"?(panel.light||panel.oled?"Ultra effects apply to Black Glass; this surface stays opaque.":"Translucent glass, cursor edge sheen and animated transitions."):"Subtle glass, restrained motion and no moving highlights."; color:panel.muted; Layout.fillWidth:true; wrapMode:Text.Wrap; font.pixelSize:12}
                    Label{text:"Accent colour"; font.weight:Font.DemiBold}
                    Flow {Layout.fillWidth:true; spacing:8
                        Repeater {model:["gold","ice","mint","rose","violet"]
                            C.AbstractButton {id:swatch; required property string modelData; objectName:"accent-"+modelData; width:38;height:38;hoverEnabled:true;Accessible.name:modelData; onClicked:panel.setting("accent",modelData)
                                background:Rectangle {radius:19;color:panel.accentPalette[swatch.modelData][panel.light?1:0]; border.width:swatch.activeFocus||panel.prefs.accent===swatch.modelData?2:0;border.color:panel.ink}
                                contentItem:Glyph{kind:"check";tint:panel.light?"white":"#17171a";visible:(panel.prefs.accent||"gold")===swatch.modelData}
                            }
                        }
                    }
                    Label{text:"Weather";font.weight:Font.DemiBold}
                    Flow { Layout.fillWidth:true; spacing:6
                        Repeater {model:[{key:"none",name:"Off"},{key:"snow",name:"Snow"},{key:"rain",name:"Rain"},{key:"sun",name:"Sun"}]
                            Button { required property var modelData; objectName:"weather-"+modelData.key; text:modelData.name; selected:(panel.prefs.desktop_weather||"none")===modelData.key; onClicked:panel.setting("desktop_weather",modelData.key) }
                        }
                    }
                    Label{text:({none:"No weather on the desktop.",snow:"Snow falls over the desktop and settles on the tops of open windows.",rain:"Rain falls, splashes on window tops and the floor.",sun:"Sunshine from the top-right corner and a strip of sand along the bottom."})[panel.prefs.desktop_weather||"none"]; color:panel.muted; Layout.fillWidth:true; wrapMode:Text.Wrap; font.pixelSize:12}
                    Label{text:"Surface";font.weight:Font.DemiBold}
                    Label{text:"Saved locally. Applies to the entire control panel.";color:panel.muted;wrapMode:Text.Wrap;Layout.fillWidth:true}
                    Repeater{
                        model:[{key:"dark",name:"Black Glass",desc:"Translucent black with a fine edge sheen",bg:"#09090b",fg:"#f8f8fa",a:"#f2bd63"},{key:"light",name:"Paper",desc:"Warm neutral light surfaces",bg:"#f6f5f2",fg:"#22282a",a:"#805000"},{key:"oled",name:"OLED",desc:"Opaque true black, no glass sheen",bg:"#000000",fg:"#f8f8fa",a:"#f2bd63"}]
                        C.AbstractButton{
                            id:themeButton
                            required property var modelData
                            objectName:"theme-"+modelData.key
                            Layout.fillWidth:true;implicitHeight:76;hoverEnabled:true;focusPolicy:Qt.StrongFocus
                            Accessible.name:modelData.name
                            onClicked:panel.setting("ui_theme",modelData.key)
                            background:Rectangle{radius:6;color:themeButton.hovered?panel.hoverFill:"transparent";Rectangle{width:parent.width;height:1;anchors.bottom:parent.bottom;color:panel.line}}
                            contentItem:RowLayout{
                                spacing:14
                                Rectangle{Layout.preferredWidth:80;Layout.preferredHeight:48;radius:5;color:themeButton.modelData.bg;border.color:panel.line
                                    Rectangle{x:9;y:10;width:45;height:4;radius:2;color:themeButton.modelData.fg}
                                    Rectangle{x:9;y:23;width:60;height:3;radius:1;color:themeButton.modelData.fg;opacity:.45}
                                    Rectangle{x:9;y:33;width:20;height:6;radius:2;color:themeButton.modelData.a}
                                }
                                ColumnLayout{Layout.fillWidth:true;spacing:4
                                    Label{text:themeButton.modelData.name;font.weight:Font.DemiBold}
                                    Label{text:themeButton.modelData.desc;color:panel.muted;font.pixelSize:12;Layout.fillWidth:true;wrapMode:Text.Wrap}
                                }
                                Glyph{kind:"check";tint:panel.accent;visible:panel.theme===themeButton.modelData.key}
                            }
                        }
                    }
                }
            }
            // A single viewport; hidden sections never contribute their height.
        }
            }
        }
        Rectangle{Layout.fillWidth:true;height:1;color:panel.line}
        RowLayout{
            Layout.fillWidth:true;Layout.preferredHeight:34;Layout.leftMargin:16;Layout.rightMargin:14;spacing:7
            Rectangle{width:6;height:6;radius:3;color:controller.settingsError!==""?"#d65d49":panel.accent}
            Label{Layout.fillWidth:true;text:controller.settingsError!==""?controller.settingsError:!controller.profileLoaded?"Loading preferences…":controller.saving?"Saving…":"Saved locally";color:panel.muted;font.pixelSize:11;elide:Text.ElideRight}
            Label{text:"Local settings";color:panel.muted;font.pixelSize:10;visible:panel.width>370}
        }
    }
    NumberAnimation {id:pageFade; target:scroll; property:"opacity"; from:.65;to:1;duration:panel.motionDuration}
    onPageChanged:{scroll.contentY=0;if(!panel.effectsOff)pageFade.restart();else scroll.opacity=1}
    // Guided setup replaces the content instead of stacking another dashboard.
    Rectangle{
        id:guide
        anchors.fill:parent;anchors.margins:1;color:panel.surface;radius:20;visible:panel.showGuide;z:10
        MouseArea{anchors.fill:parent;acceptedButtons:Qt.AllButtons}
        ColumnLayout{
            anchors.fill:parent;anchors.margins:18;spacing:12
            RowLayout{Layout.fillWidth:true
                Label{text:"Tux  /  Quick start";color:panel.muted;font.weight:Font.DemiBold;font.pixelSize:12}
                Item{Layout.fillWidth:true}
                Label{text:(panel.guideStep+1)+" of 3";color:panel.muted;font.pixelSize:12}
            }
            RowLayout{Layout.fillWidth:true;spacing:4
                Repeater{model:3;Rectangle{required property int index;Layout.fillWidth:true;height:3;radius:1.5;color:index<=panel.guideStep?panel.accent:panel.line}}
            }
            Flickable{
                Layout.fillWidth:true;Layout.fillHeight:true;clip:true;contentWidth:width;contentHeight:Math.max(height,guideColumn.implicitHeight+20)
                C.ScrollBar.vertical:C.ScrollBar{policy:C.ScrollBar.AsNeeded}
                ColumnLayout{
                    id:guideColumn;width:Math.min(parent.width,540);x:(parent.width-width)/2;y:Math.max(0,(parent.height-implicitHeight)/2);spacing:13
                    Preview{Layout.alignment:Qt.AlignHCenter;Layout.preferredWidth:panel.compact?128:192;Layout.preferredHeight:panel.compact?128:192;pixelPerfect:true;raw:"frames/idle"+Math.floor(panel.tick/4)%8+".png";outfit:panel.guideStep===1?({head:"crown",face:"glasses",neck:"scarf"}):({})}
                    Label{Layout.fillWidth:true;horizontalAlignment:Text.AlignHCenter;wrapMode:Text.Wrap;font.pixelSize:25;font.weight:Font.DemiBold;text:["Meet your Tux","Find your style","Make yourself at home"][panel.guideStep]}
                    Label{Layout.fillWidth:true;horizontalAlignment:Text.AlignHCenter;wrapMode:Text.Wrap;color:panel.muted;font.pixelSize:14;text:["A little companion for your Linux desktop. Middle-click him to open this panel, or configure Super + Alt + A in Hyprland.","Combine a hat, glasses, neckwear and headphones. A new piece replaces only its own slot. Tap an equipped piece to remove it.","Choose how Tux plays, works and reacts. Game recognition uses local screenshots and can be disabled in Behaviour. Your choices are saved locally."][panel.guideStep]}
                    Rectangle {
                        Layout.alignment:Qt.AlignHCenter;Layout.preferredWidth:Math.min(guideColumn.width,360);Layout.preferredHeight:46;radius:6;color:panel.well
                        Label {anchors.fill:parent;anchors.margins:8;verticalAlignment:Text.AlignVCenter;horizontalAlignment:Text.AlignHCenter;wrapMode:Text.Wrap;color:panel.accent;font.pixelSize:12;font.weight:Font.DemiBold;text:["Middle-click   /   Super + Alt + A","Head  +  Face  +  Neck  +  Audio","Behaviour   /   Game recognition"][panel.guideStep]}
                    }
                }
            }
            RowLayout{
                Layout.fillWidth:true;spacing:8
                Button{objectName:"skipGuide";text:"Skip";quiet:true;onClicked:panel.finishGuide()}
                Item{Layout.fillWidth:true}
                Button{objectName:"backGuide";text:"Back";quiet:true;visible:panel.guideStep>0;onClicked:panel.guideStep--}
                Button{objectName:"nextGuide";text:panel.guideStep===2?"Get started":"Continue";primary:true;onClicked:panel.guideStep<2?panel.guideStep++:panel.finishGuide()}
            }
        }
    }
}
