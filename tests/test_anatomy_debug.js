// The debug index is not imported by the normal shell. Validate every record
// against the actual packaged pose and catalog data, using Node, not Qt.
const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert');
const root=path.join(__dirname,'..'),read=f=>fs.readFileSync(path.join(root,f),'utf8');
const ctx={};vm.createContext(ctx);vm.runInContext(read('anatomy_debug.js'),ctx);
const frames=JSON.parse(read('anatomy_landmarks.json')),catalog=JSON.parse(read('wardrobe_catalog.json'));
assert.equal(JSON.stringify(ctx.frames),JSON.stringify(frames));
const all=Object.values(ctx.groups).flat();assert.equal(all.length,599);assert.equal(new Set(all).size,599);
assert.equal(Object.keys(ctx.groups).length,29);
for(const n of all){assert(frames[n]);assert.equal(Object.keys(ctx.layers[n]).length,40);for(const item of catalog){const [b,t]=ctx.layers[n][item.key];assert.equal(b.length,4);assert(b.every(Number.isFinite));assert(b[0]>-32&&b[1]>-32&&b[2]<160&&b[3]<160);assert(t.length>=1&&t.length<=2);for(const p of t){assert.equal(p.length,2);assert(p.every(Number.isFinite));}}}
assert(!read('shell.qml').includes('anatomy_debug.js'));assert(!read('WardrobePanel.qml').includes('anatomy_debug.js'));
assert(read('WardrobeDebug.qml').includes('WardrobeOverlay {'));assert(read('start.sh').includes('--wardrobe-debug'));
console.log('PASS developer-only index: 599 frames, 29 groups, 23,960 item bounds; same pose data; normal shell does not import diagnostic index');
