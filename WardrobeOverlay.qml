import QtQuick
import "wardrobe.js" as Wardrobe

// Render exactly one tile from the active accessory page. The 32px padding
// allows tall hats without changing the pet's original 128px hitbox.
Item {
    id: overlay
    property string raw: ""
    property var itemKey: ""
    property real baseSize: 128
    property bool flipped: false
    property bool smoothRendering: false
    readonly property var tile: Wardrobe.frameTile(raw,itemKey)
    // Same animation page stays resident through all eight Climb frames.
    readonly property string atlasSource: tile===null ? "" : tile.source
    width:baseSize*1.5;height:baseSize*1.5
    x:-baseSize*.25;y:-baseSize*.25
    visible:tile!==null
    clip:true
    transform: Scale {origin.x:overlay.width/2;origin.y:overlay.height/2;xScale:overlay.flipped?-1:1}
    Image {
        source:overlay.atlasSource
        x:overlay.tile===null?0:-overlay.tile.col*overlay.width
        y:overlay.tile===null?0:-overlay.tile.row*overlay.height
        width:overlay.width*4;height:overlay.height*2
        cache:true
        asynchronous:false
        smooth:overlay.smoothRendering
        fillMode:Image.Stretch
    }
}
