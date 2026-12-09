const fs=require('fs'), vm=require('vm'), path=require('path'), assert=require('assert');
const root=path.join(__dirname,'..'),ctx={};vm.createContext(ctx);vm.runInContext(fs.readFileSync(path.join(root,'wardrobe.js'),'utf8'),ctx);
const catalog=JSON.parse(fs.readFileSync(path.join(root,'wardrobe_catalog.json'))),mapping=JSON.parse(fs.readFileSync(path.join(root,'wardrobe_atlas.json')));
assert.equal(JSON.stringify(ctx.items),JSON.stringify(catalog));assert.equal(JSON.stringify(ctx.frameMap),JSON.stringify(mapping));
assert.equal(catalog.length,40);assert.equal(Object.keys(mapping).length,599);
for (const item of catalog) {
  assert.equal(ctx.slotFor(item.key),item.slot.toLowerCase());
  for(const [name,[page,col,row]] of Object.entries(mapping)){
    const t=ctx.frameTile(`frames/${name}.png`,item.key);assert.equal(t.col,col);assert.equal(t.row,row);assert.equal(t.source,`art/atlas-${item.key}-${page}.png`);assert(fs.existsSync(path.join(root,t.source)));
  }
}
for(const key of [undefined,null,'','../../bad','constructor','toString','__proto__'])assert.equal(ctx.frameTile('frames/idle0.png',key),null);
for(const raw of ['','../x.png','constructor','__proto__',null,undefined])assert.equal(ctx.frameTile(raw,'crown'),null);
console.log('PASS JS catalog, all 23,960 atlas references and invalid IDs');
const qml=fs.readFileSync(path.join(root,'WardrobePanel.qml'),'utf8');
const save=qml.match(/function savePreset\(\) \{[\s\S]*?\n    \}/)[0];
const remove=qml.match(/function removePreset\([^\n]+/)[0];
const wear=qml.match(/function wearPreset\([^\n]+/)[0];
const ui={presets:[],prefs:{outfit:{head:'crown',face:'glasses'}},presetName:'King',react:()=>{}};
ui.controller={setLife:(k,v)=>{ui.prefs[k]=v;if(k==='outfit_presets')ui.presets=v;}};vm.createContext(ui);vm.runInContext(save+'\n'+remove+'\n'+wear,ui);
ui.savePreset();assert.equal(ui.presets.length,1);assert.equal(ui.presets[0].name,'King');assert.equal(ui.presets[0].outfit.head,'crown');
ui.presetName='king';ui.prefs.outfit={head:'hat'};ui.savePreset();assert.equal(ui.presets.length,1);assert.equal(ui.presets[0].outfit.head,'hat');
ui.prefs.outfit={};ui.wearPreset(ui.presets[0]);assert.equal(ui.prefs.outfit.head,'hat');ui.removePreset('king');assert.equal(ui.presets.length,0);
ui.presetName='';ui.savePreset();assert.equal(ui.presets.length,0);
console.log('PASS preset create, case-insensitive replace, apply, remove, blank name guard (JS only)');
