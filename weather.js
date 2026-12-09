// Pure weather helpers shared by the Wayland shell and regression tests.
// Coordinates are logical pixels on the pet's monitor, time is seconds.
var kinds = ["none", "snow", "rain", "sun"]
var minLandingY = 48      // ignore windows hugging the top edge (maximised, bars)
var windowPileMax = 18    // px of snow that can settle on a window
var floorPileMax = 24     // px of snow along the bottom edge
var meltPerSecond = 2.4   // px/s while snow is switched off
var maxPlatforms = 24

function normalize(kind) {
    return kinds.indexOf(kind) >= 0 ? kind : "none"
}
function particleCount(kind, effects) {
    var base = kind === "rain" ? 120 : kind === "snow" ? 110 : 0
    if (effects === "performance") return Math.round(base * .4)
    if (effects === "ultra") return Math.round(base * 1.6)
    return base
}
// First window top crossed by a particle falling from oldY to newY at x.
function landing(platforms, x, oldY, newY) {
    var best = null
    for (var i = 0; i < platforms.length && i < maxPlatforms; i++) {
        var p = platforms[i]
        if (!p || !isFinite(p.x) || !isFinite(p.y) || !isFinite(p.w) || p.y < minLandingY) continue
        if (x >= p.x && x <= p.x + p.w && oldY <= p.y && newY >= p.y && (best === null || p.y < best.y)) best = p
    }
    return best
}
// Narrow windows gain as fast as wide ones, so every sill fills in about 25 s.
function pileGain(width) {
    return 130 / Math.max(150, width)
}
function addPile(piles, id, width) {
    piles[id] = Math.min(windowPileMax, (piles[id] || 0) + pileGain(width))
}
function addFloor(piles, width) {
    piles.__floor = Math.min(floorPileMax, (piles.__floor || 0) + pileGain(width))
}
// Drop piles of windows that are gone; the floor drift stays.
function prune(piles, platforms) {
    var live = {}
    for (var i = 0; i < platforms.length; i++) if (platforms[i] && platforms[i].id !== undefined) live[platforms[i].id] = true
    for (var k in piles) if (k !== "__floor" && !live[k]) delete piles[k]
}
function melt(piles, dt) {
    var any = false
    for (var k in piles) {
        piles[k] = Math.max(0, piles[k] - meltPerSecond * dt)
        if (piles[k] <= 0) delete piles[k]
        else any = true
    }
    return any
}
function hasPiles(piles) {
    for (var k in piles) return true
    return false
}
