import QtQuick
import "wardrobe.js" as Wardrobe
Item {
    id: root
    property alias settings: mock.lifeSettings
    property alias panel: panel
    property alias controller: mock
    width:960;height:650
    QtObject {
        id:mock
        property var lifeSettings: ({outfit:{},outfit_presets:[],onboarding_seen:false,ui_theme:"dark",effects:"balanced",accent:"gold",music:true,work:true,cursor:true,companion:false,ocr:true,terminal:true,battery:true,sounds:false,performance:false,follow_monitor:false,weather:"none"})
        property bool profileLoaded:true
        property bool menuOpen:true
        property bool saving:false
        property string settingsError:""
        property string monitorName:"DP-1"
        property var outfitOrder:["neck","face","audio","head"]
        function slotFor(key){return Wardrobe.slotFor(key)}
        function equipped(key){return lifeSettings.outfit[slotFor(key)]===key}
        function setLife(key,value){var p=Object.assign({},lifeSettings);p[key]=value;lifeSettings=p}
        function chooseAccessory(key){var o=Object.assign({},lifeSettings.outfit);if(key==="none")o={};else{var s=slotFor(key);if(o[s]===key)delete o[s];else o[s]=key}setLife("outfit",o)}
    }
    WardrobePanel {id:panel;objectName:"panel";anchors.fill:parent;controller:mock;visible:mock.menuOpen}
}
