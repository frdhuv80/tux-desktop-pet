import QtQuick
import "weather.js" as Weather

// Desktop weather drawn behind Tux. It is never part of the input mask, so
// clicks always reach the windows underneath.
Item {
    id: weatherRoot
    // "none" | "snow" | "rain" | "sun"
    property string kind: "none"
    // "performance" | "balanced" | "ultra"
    property string effects: "balanced"
    // Window tops on this monitor: [{id, x, y, w}] from toy.py --world.
    property var platforms: []

    property var _piles: ({})   // mutated every tick, published below
    property var piles: ({})    // reassigned ~5 times per second for bindings
    property real _publish: 0
    property int _nextSplash: 0
    property int _nextSpray: 0
    readonly property bool particles: kind === "snow" || kind === "rain"
    readonly property bool live: kind !== "none" || Weather.hasPiles(piles)
    readonly property bool still: effects === "performance"
    readonly property real windX: .174   // sin(10 deg): rain leans with the wind
    readonly property real windY: .985
    signal tick(real dt)

    visible: live
    z: -1

    onPlatformsChanged: Weather.prune(_piles, platforms || [])
    function splash(x, y, floorHit) {
        var item = splashes.itemAt(_nextSplash)
        _nextSplash = (_nextSplash + 1) % splashes.count
        if (item) item.fire(x, y, floorHit)
        var jet = sprays.itemAt(_nextSpray)
        _nextSpray = (_nextSpray + 1) % sprays.count
        if (jet) jet.fire(x, y, floorHit)
    }

    Timer {
        property real last: 0
        interval: 33
        repeat: true
        running: weatherRoot.particles || Weather.hasPiles(weatherRoot.piles)
        onRunningChanged: last = Date.now()
        onTriggered: {
            var now = Date.now()
            var dt = Math.min(.1, Math.max(0, (now - last) / 1000))
            last = now
            if (weatherRoot.particles) weatherRoot.tick(dt)
            if (weatherRoot.kind !== "snow" && Weather.hasPiles(weatherRoot._piles)) Weather.melt(weatherRoot._piles, dt)
            weatherRoot._publish += dt
            if (weatherRoot._publish > .2) {
                weatherRoot._publish = 0
                weatherRoot.piles = Object.assign({}, weatherRoot._piles)
            }
        }
    }

    // ---- snow on window tops and along the bottom edge -------------------
    Repeater {
        model: weatherRoot.platforms ? Weather.maxPlatforms : 0
        delegate: Item {
            id: sill
            required property int index
            readonly property var plat: index < weatherRoot.platforms.length ? weatherRoot.platforms[index] : null
            readonly property bool usable: plat !== null && plat.y >= Weather.minLandingY
            readonly property real pile: usable ? (weatherRoot.piles[plat.id] || 0) : 0
            visible: usable && (pile > .35 || weatherRoot.kind === "rain")
            x: plat ? plat.x : 0
            y: plat ? plat.y : 0
            width: plat ? plat.w : 0
            height: Math.max(22, pile + 10)
            Rectangle {
                visible: sill.pile > .35
                width: sill.width
                height: Math.max(1, Math.min(6, sill.pile * .45))
                y: -height - Math.max(0, sill.pile * .25)
                radius: height / 2
                color: "#edf6ff"
                opacity: .95
            }
            Rectangle {
                visible: sill.pile > .35
                width: sill.width
                height: sill.pile
                y: -height
                radius: Math.min(8, height / 2)
                gradient: Gradient {
                    GradientStop { position: 0; color: "#ffffff" }
                    GradientStop { position: .55; color: "#f6fbff" }
                    GradientStop { position: 1; color: "#d9e8f7" }
                }
                Behavior on height { enabled: !weatherRoot.still; NumberAnimation { duration: 220 } }
            }
            Repeater {
                id: sillLumps
                model: sill.pile > .35 ? Math.max(3, Math.min(18, Math.round(sill.width / 42))) : 0
                delegate: Rectangle {
                    required property int index
                    readonly property real lumps: Math.max(1, sill.pile)
                    width: 10 + (index % 3) * 4
                    height: Math.max(4, lumps * (.42 + (index % 4) * .06))
                    radius: height / 2
                    x: Math.min(Math.max(0, index * (sill.width / Math.max(1, sillLumps.count)) - width * .25), Math.max(0, sill.width - width))
                    y: -height - Math.max(0, sill.pile * .38) + (index % 2)
                    color: index % 4 === 0 ? "#f7fbff" : index % 3 === 0 ? "#eef7ff" : "#ffffff"
                    opacity: .96
                }
            }
            Rectangle {   // wet edge while it rains
                visible: weatherRoot.kind === "rain"
                width: sill.width
                height: 2
                y: -1
                color: "#a9cfff"
                opacity: .42
            }
            Rectangle {
                visible: weatherRoot.kind === "rain"
                width: sill.width
                height: 5
                y: -4
                radius: 2.5
                color: "#9ac8ff"
                opacity: .14
            }
        }
    }
    Item {   // fluffy snow drift along the bottom edge
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: Math.max(0, weatherRoot.piles.__floor || 0) + 12
        visible: (weatherRoot.piles.__floor || 0) > .35
        Rectangle {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            height: Math.max(0, weatherRoot.piles.__floor || 0)
            radius: Math.min(10, height / 2)
            gradient: Gradient {
                GradientStop { position: 0; color: "#ffffff" }
                GradientStop { position: .5; color: "#f5fbff" }
                GradientStop { position: 1; color: "#d7e7f6" }
            }
            Behavior on height { enabled: !weatherRoot.still; NumberAnimation { duration: 220 } }
        }
        Repeater {
            id: floorLumps
            model: Math.max(6, Math.min(40, Math.round(weatherRoot.width / 48)))
            delegate: Rectangle {
                required property int index
                readonly property real floorPile: Math.max(1, weatherRoot.piles.__floor || 0)
                visible: (weatherRoot.piles.__floor || 0) > .35
                width: 18 + (index % 3) * 8
                height: Math.max(4, floorPile * (.42 + (index % 5) * .08))
                radius: height / 2
                x: Math.min(Math.max(0, index * (weatherRoot.width / Math.max(1, floorLumps.count)) - width * .18), Math.max(0, weatherRoot.width - width))
                y: parent.height - (weatherRoot.piles.__floor || 0) - height * (.55 + (index % 2) * .08)
                color: index % 5 === 0 ? "#eef7ff" : index % 2 === 0 ? "#ffffff" : "#f7fbff"
                opacity: .98
            }
        }
    }
    Rectangle {   // wet shimmer / shallow puddle on the floor while it rains
        visible: weatherRoot.kind === "rain"
        anchors.bottom: parent.bottom
        width: parent.width
        height: 16
        gradient: Gradient {
            GradientStop { position: 0; color: "#006fa8ff" }
            GradientStop { position: 1; color: "#386fa8ff" }
        }
        opacity: .75
    }
    Repeater {
        model: weatherRoot.kind === "snow" ? Weather.particleCount("snow", weatherRoot.effects) : 0
        delegate: Rectangle {
            id: flake
            property real fx: Math.random() * Math.max(1, weatherRoot.width)
            property real fy: Math.random() * Math.max(1, weatherRoot.height)
            property real swayT: Math.random() * 6.283
            readonly property real dia: 2.4 + Math.random() * 4.2
            readonly property real fall: 28 + Math.random() * 46
            readonly property real phase: Math.random() * 6.283
            readonly property real sway: 6 + Math.random() * 16
            width: dia
            height: dia
            radius: dia / 2
            x: fx + Math.sin(swayT + phase) * sway
            y: fy
            color: "#ffffff"
            opacity: .5 + .4 * (dia - 2) / 3.6
            function respawn() {
                fx = Math.random() * Math.max(1, weatherRoot.width)
                fy = -dia - Math.random() * 40
            }
            Connections {
                target: weatherRoot
                function onTick(dt) {
                    flake.swayT += dt * (.6 + flake.dia * .12)
                    var ny = flake.fy + flake.fall * dt * (.7 + flake.dia * .15)
                    var hit = Weather.landing(weatherRoot.platforms || [], flake.x, flake.fy, ny)
                    if (hit) {
                        Weather.addPile(weatherRoot._piles, hit.id, hit.w)
                        flake.respawn()
                    } else if (ny >= weatherRoot.height - 1) {
                        Weather.addFloor(weatherRoot._piles, weatherRoot.width)
                        flake.respawn()
                    } else {
                        flake.fy = ny
                    }
                }
            }
        }
    }

    // ---- rain ---------------------------------------------------------------
    Repeater {
        model: weatherRoot.kind === "rain" ? Weather.particleCount("rain", weatherRoot.effects) : 0
        delegate: Rectangle {
            id: drop
            property real fx: -120 + Math.random() * (Math.max(1, weatherRoot.width) + 120)
            property real fy: Math.random() * Math.max(1, weatherRoot.height)
            readonly property real len: 10 + Math.random() * 12
            readonly property real speed: 620 + Math.random() * 420
            width: 1.8
            height: len
            radius: .75
            x: fx
            y: fy
            rotation: -10
            color: "#bcd9ff"
            opacity: .42 + (len - 10) / 12 * .28
            function respawn() {
                fx = -120 + Math.random() * (Math.max(1, weatherRoot.width) + 120)
                fy = -len - Math.random() * 60
            }
            Connections {
                target: weatherRoot
                function onTick(dt) {
                    var nx = drop.fx + drop.speed * weatherRoot.windX * dt
                    var ny = drop.fy + drop.speed * weatherRoot.windY * dt
                    var hit = Weather.landing(weatherRoot.platforms || [], nx, drop.fy + drop.len, ny + drop.len)
                    if (hit) {
                        if (Math.random() < .4) weatherRoot.splash(nx, hit.y, false)
                        drop.respawn()
                    } else if (ny + drop.len >= weatherRoot.height - 10) {
                        if (Math.random() < .85) weatherRoot.splash(nx, weatherRoot.height - 10, true)
                        drop.respawn()
                    } else {
                        drop.fx = nx
                        drop.fy = ny
                    }
                }
            }
        }
    }
    Repeater {   // puddle ripples where drops land
        id: splashes
        model: 36
        delegate: Item {
            id: ring
            property real sx: 0
            property real sy: 0
            property real age: 1
            property bool floorHit: false
            visible: weatherRoot.kind === "rain" && age < 1
            width: 10 + age * 28
            height: width * (floorHit ? .38 : .28)
            x: sx - width / 2
            y: sy - height / 2
            opacity: (1 - age) * (floorHit ? .9 : .7)
            Rectangle {
                anchors.fill: parent
                radius: height / 2
                color: "transparent"
                border.width: floorHit ? 1.6 : 1.2
                border.color: floorHit ? "#eff8ff" : "#d6e8ff"
            }
            Rectangle {
                anchors.centerIn: parent
                width: parent.width * .42
                height: parent.height * .32
                radius: height / 2
                color: floorHit ? "#b8dcff" : "#d9ecff"
                opacity: .28 * (1 - ring.age)
            }
            function fire(px, py, onFloor) { sx = px; sy = py; floorHit = !!onFloor; age = 0 }
            Connections {
                target: weatherRoot
                function onTick(dt) {
                    if (ring.age < 1) ring.age = Math.min(1, ring.age + dt / (ring.floorHit ? .55 : .4))
                }
            }
        }
    }
    Repeater {   // small upward droplets for the splash
        id: sprays
        model: 24
        delegate: Item {
            id: jet
            property real sx: 0
            property real sy: 0
            property real vx: 0
            property real vy: 0
            property real age: 1
            property bool floorHit: false
            visible: weatherRoot.kind === "rain" && age < 1
            width: 1
            height: 1
            Rectangle {
                width: jet.floorHit ? 2.8 : 2.2
                height: jet.floorHit ? 5.4 : 4.2
                radius: width / 2
                x: jet.sx + jet.vx * jet.age - width / 2
                y: jet.sy + jet.vy * jet.age + 34 * jet.age * jet.age - height / 2
                color: jet.floorHit ? "#dff0ff" : "#cfe6ff"
                opacity: (1 - jet.age) * .9
            }
            function fire(px, py, onFloor) {
                sx = px
                sy = py
                floorHit = !!onFloor
                age = 0
                vx = (Math.random() - .5) * (floorHit ? 18 : 12)
                vy = -(floorHit ? (18 + Math.random() * 20) : (8 + Math.random() * 12))
            }
            Connections {
                target: weatherRoot
                function onTick(dt) {
                    if (jet.age < 1) jet.age = Math.min(1, jet.age + dt / (jet.floorHit ? .42 : .32))
                }
            }
        }
    }

    // ---- sun and sand ---------------------------------------------------------
    Item {
        id: sun
        visible: weatherRoot.kind === "sun"
        width: 900
        height: 900
        x: weatherRoot.width - 64 - width / 2
        y: 16 - height / 2
        Canvas {   // warm halo, painted once
            anchors.fill: parent
            Component.onCompleted: requestPaint()
            onVisibleChanged: if (visible) requestPaint()
            onPaint: {
                var c = getContext("2d")
                c.clearRect(0, 0, width, height)
                var g = c.createRadialGradient(450, 450, 20, 450, 450, 450)
                g.addColorStop(0, "rgba(255,226,140,0.55)")
                g.addColorStop(.12, "rgba(255,208,110,0.30)")
                g.addColorStop(.4, "rgba(255,190,90,0.10)")
                g.addColorStop(1, "rgba(255,180,80,0)")
                c.fillStyle = g
                c.fillRect(0, 0, width, height)
            }
        }
        Canvas {   // slowly turning rays, painted once and rotated on the GPU
            id: rays
            anchors.fill: parent
            Component.onCompleted: requestPaint()
            onVisibleChanged: if (visible) requestPaint()
            NumberAnimation on rotation {
                from: 0
                to: 360
                duration: 240000
                loops: Animation.Infinite
                running: sun.visible && !weatherRoot.still
            }
            onPaint: {
                var c = getContext("2d")
                c.clearRect(0, 0, width, height)
                c.translate(450, 450)
                var reach = [430, 320, 400, 300, 440, 330, 390, 310]
                for (var i = 0; i < 16; i++) {
                    var far = reach[i % reach.length]
                    c.save()
                    c.rotate(i * Math.PI / 8)
                    var g = c.createLinearGradient(0, 60, 0, far)
                    g.addColorStop(0, "rgba(255,232,150,0.20)")
                    g.addColorStop(1, "rgba(255,232,150,0)")
                    c.fillStyle = g
                    c.beginPath()
                    c.moveTo(-6, 60)
                    c.lineTo(6, 60)
                    c.lineTo(34, far)
                    c.lineTo(-34, far)
                    c.closePath()
                    c.fill()
                    c.restore()
                }
            }
        }
        Rectangle {
            id: disc
            anchors.centerIn: parent
            width: 88
            height: 88
            radius: 44
            border.width: 6
            border.color: "#55ffe08a"
            gradient: Gradient {
                GradientStop { position: 0; color: "#fff7c8" }
                GradientStop { position: 1; color: "#ffc94d" }
            }
            SequentialAnimation on opacity {
                running: sun.visible && !weatherRoot.still
                loops: Animation.Infinite
                NumberAnimation { from: .88; to: 1; duration: 2600; easing.type: Easing.InOutSine }
                NumberAnimation { from: 1; to: .88; duration: 2600; easing.type: Easing.InOutSine }
            }
        }
    }
    Image {
        visible: weatherRoot.kind === "sun"
        source: "art/sand.png"
        fillMode: Image.TileHorizontally
        anchors.bottom: parent.bottom
        width: parent.width
        height: 40
        smooth: true
        cache: true
    }
}
