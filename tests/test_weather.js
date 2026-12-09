const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const w=vm.createContext({});vm.runInContext(fs.readFileSync('weather.js','utf8'),w);
// settings validation
for(const k of ['none','snow','rain','sun'])assert.equal(w.normalize(k),k);
for(const bad of [undefined,null,'','hail',7,['snow']])assert.equal(w.normalize(bad),'none');
// particle budget follows the glass-quality setting
assert.equal(w.particleCount('sun','balanced'),0);assert.equal(w.particleCount('none','ultra'),0);
for(const kind of ['snow','rain']){const p=w.particleCount(kind,'performance'),b=w.particleCount(kind,'balanced'),u=w.particleCount(kind,'ultra');assert.ok(0<p&&p<b&&b<u&&u<=200)}
// a particle lands on the first window top it crosses, not on windows beside or above it
const wins=[{id:'a',x:100,y:300,w:400},{id:'b',x:150,y:500,w:100},{id:'top',x:0,y:10,w:2000},{id:'bad',x:NaN,y:100,w:50}];
assert.equal(w.landing(wins,200,290,310).id,'a');
assert.equal(w.landing(wins,200,490,510).id,'b');
assert.equal(w.landing(wins,200,200,700).id,'a');           // fast fall lands on the upper window
assert.equal(w.landing(wins,50,290,310),null);              // beside the window
assert.equal(w.landing(wins,200,310,330),null);             // already below the top
assert.equal(w.landing(wins,300,0,20),null);                // top-hugging windows are ignored
assert.equal(w.landing([],10,0,100),null);
// piles grow until the cap; narrow windows fill as fast as wide ones
let piles={};
for(let i=0;i<10000;i++)w.addPile(piles,'a',400);
assert.equal(piles.a,w.windowPileMax);
for(let i=0;i<10000;i++)w.addFloor(piles,1920);
assert.equal(piles.__floor,w.floorPileMax);
assert.equal(w.pileGain(10),w.pileGain(150));assert.ok(w.pileGain(300)>w.pileGain(1500));
// closed windows lose their snow, the floor drift stays
piles={a:5,b:3,__floor:4};w.prune(piles,[{id:'a'}]);assert.deepEqual(Object.assign({},piles),{a:5,__floor:4});
// snow melts away completely once switched off
piles={a:5,b:2,__floor:8};let steps=0;while(w.melt(piles,.033)&&steps<1000)steps++;
assert.ok(steps<=Math.ceil(8/w.meltPerSecond/.033)+1&&!w.hasPiles(piles),steps);
console.log('PASS weather: validation, particle budget, window landing, snow piles, melting');

const qml=fs.readFileSync("WeatherLayer.qml","utf8");
assert.ok(qml.includes("id: weatherRoot"));
assert.equal((qml.match(/target: weatherRoot\b/g)||[]).length,4);
assert.ok(!/target: layer\b/.test(qml));
