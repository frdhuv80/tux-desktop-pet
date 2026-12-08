// Pure motion math shared by the Wayland shell, preview and regression tests.
// Coordinates and velocities are logical pixels and seconds.
var fixedDt = 1 / 60
function clockBudget(elapsed, remainder) {
    // A suspended session must resume in place, not execute a giant catch-up jump.
    if (!isFinite(elapsed) || elapsed < 0 || elapsed > .5) return {steps:0, remainder:0}
    var total = Math.min(.25, elapsed + remainder)
    var steps = Math.min(15, Math.floor((total + 1e-9) / fixedDt))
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

function restorePosition(x,y,width,floor,oldFloor,interrupted,platform) {
    var nx=Math.max(0,Math.min(Math.max(0,width-128),isFinite(x)?x:100))
    var invalid=!isFinite(y)||y<0||y>floor
    var reset=interrupted||invalid||platform
    return {x:nx,y:reset||Math.abs(y-oldFloor)<2?floor:y,reset:reset}
}
