// Pure motion math shared by the Wayland shell, preview and regression tests.
// Coordinates and velocities are logical pixels and seconds.
var fixedDt = 1 / 120
function clockBudget(elapsed, remainder) {
    // A suspended session must resume in place, not execute a giant catch-up jump.
    if (!isFinite(elapsed) || elapsed < 0 || elapsed > .5) return {steps:0, remainder:0}
    var total = Math.min(.25, elapsed + remainder)
    var steps = Math.min(30, Math.floor((total + 1e-9) / fixedDt))
    return {steps:steps, remainder:Math.max(0,total-steps*fixedDt)}
}
function locomotion(mode) {
    return mode === "walk" || mode === "run" || mode === "parkourRun"
}
function strideDistance(mode, speed) {
    // Preserve the original seven distinct walk drawings and the running poses.
    // At the nominal speeds these reproduce the original gait cadence.
    return mode === "walk" ? 51 : 120
}
function advanceGait(phase, mode, displacement) {
    return (phase + Math.abs(displacement) / strideDistance(mode)) % 1
}
function gaitIndex(phase, count) {
    return Math.min(count-1,Math.max(0,Math.floor(((phase%1+1)%1)*count)))
}
function airborneFrame(mode, age, vy, thrown, spinAngle) {
    if (mode === "crouch") return 0
    if (mode === "land") return age < .10 ? 5 : 0
    if (mode === "jump") {
        if (thrown) return 2
        if (age < .075) return 1
        return vy < -170 ? 2 : vy < -35 ? 3 : 4
    }
    if (mode === "fall") {
        if (thrown) return 2
        return vy < 120 ? 0 : vy < 320 ? 1 : 3
    }
    return 0
}
function throwAngularVelocity(vx,vy,lever) {
    var speed=Math.hypot(vx,vy)
    if(speed<=180)return 0
    var direction = Math.abs(vx)>50 ? Math.sign(vx) : Math.abs(lever)>2 ? Math.sign(lever) : 1
    return direction*Math.min(920,Math.max(320,speed*.95 + Math.min(80,Math.abs(lever)*2)))
}
function normalizedAngle(angle) {return ((angle+180)%360+360)%360-180}
function recoverAngle(start,elapsed,duration) {
    var t=Math.min(1,Math.max(0,elapsed/duration))
    return start*(1-t)*(1-t)*(1-t)
}
function airStep(x,y,vx,vy,gravity,dt) {
    var nextVy=Math.min(1800,vy+gravity*dt)
    return {x:x+vx*dt,y:y+(vy+nextVy)*.5*dt,vy:nextVy}
}
function footOffset(raw,grounded) {
    if(!grounded)return 0
    var n=raw.split("/").pop().replace(/\.png$/,"")
    var m=n.match(/^walk([0-6])$/)
    if(m)return [0,0,0,0,0,1,1][Number(m[1])]
    m=n.match(/^idle([0-7])$/)
    if(m)return [1,0,0,1,0,0,0,0][Number(m[1])]
    m=n.match(/^v29_carry([0-9]+)$/)
    if(m)return [0,0,0,0,-1,0,0,0,-1,0,0,0,0,0,0,0,1,0,1,1,2,1,1,1][Number(m[1])]||0
    m=n.match(/^v29_(slide|sulk|chew|stretch)([0-9]+)$/)
    if(m){
        var offsets={slide:[7,7,8,7,7,6,6,6,7,7,8,7,7,7,6,7,6,7,7,7,6,7,6,7],sulk:[-7,-7,-7,-8,-9,-8,-8,-8,-9,-8,-7,-7,-7,-8,-8,-8,-7,-8,-8,-8,-7,-8,-8,-8],chew:[1,1,1,0,1,0,0,0,1,0,1,1,1,0,0,1,0,0,0,0,0,1,0,0],stretch:[-7,-7,-7,-7,-8,-8,-8,-8,-8,-7,-7,-7,-7,-8,-8,-8,-7,-8,-8,-8,-7,-8,-8,-8]}
        return offsets[m[1]][Number(m[2])]||0
    }
    if(/^petlove[0-3]$/.test(n))return 2
    // Running intentionally retains its airborne recovery pose.
    if(n==="run3")return 1
    if(n==="jump0" || n==="jump5" || n==="sleep1")return 1
    return 0
}

// Convex outlines measured from the original opaque sprite pixels.
// Used only near the floor during rigid-body tumble and recovery.
var supportHulls = {
    jump2:[[29,70],[47,31],[53,22],[62,19],[65,19],[75,23],[79,28],[99,68],[100,75],[95,95],[84,108],[62,112],[55,112],[45,102],[29,72]],
    fall2:[[13,58],[16,53],[47,33],[62,32],[99,35],[102,39],[114,67],[116,81],[112,90],[103,106],[85,110],[73,111],[57,111],[32,108],[23,105],[14,74]],
    jump5:[[29,98],[39,33],[44,24],[53,20],[61,21],[66,23],[72,29],[95,75],[99,99],[94,107],[81,111],[44,110],[33,107]],
    jump0:[[34,33],[38,25],[47,20],[55,20],[60,22],[66,28],[90,68],[95,90],[90,106],[76,111],[68,111],[44,109],[35,99]]
}
function rotationContactOffset(raw,angle,mirrored,clearance) {
    if(clearance>48)return 0
    var n=raw.split("/").pop().replace(/\.png$/,"")
    var hull=supportHulls[n]
    if(!hull)return footOffset(raw,clearance<.5)
    var rad=angle*Math.PI/180, sn=Math.sin(rad), cs=Math.cos(rad), bottom=-1e9
    for(var i=0;i<hull.length;i++){
        var dx=(hull[i][0]-64)*(mirrored?-1:1),dy=hull[i][1]-64
        bottom=Math.max(bottom,64+dx*sn+dy*cs)
    }
    var correction=(112-bottom)*Math.max(0,1-clearance/32)
    return Math.min(correction,clearance+112-bottom)
}

function restorePosition(x,y,width,floor,oldFloor,interrupted,platform) {
    var nx=Math.max(0,Math.min(Math.max(0,width-128),isFinite(x)?x:100))
    var invalid=!isFinite(y)||y<0||y>floor
    var reset=interrupted||invalid||platform
    return {x:nx,y:reset||Math.abs(y-oldFloor)<2?floor:y,reset:reset}
}
