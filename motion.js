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
    return direction*Math.min(920,Math.max(240,speed*.63 + Math.min(80,Math.abs(lever)*2)))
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
    // Running intentionally retains its airborne recovery pose.
    if(n==="run3")return 1
    if(n==="jump0" || n==="jump5" || n==="sleep1")return 1
    return 0
}
