// Exercise the actual QML guard, not a reimplementation.
const fs = require('fs');
const vm = require('vm');
const assert = require('assert/strict');
const qml = fs.readFileSync('shell.qml', 'utf8');
const code = qml.match(/function reactionReady\(\) \{[\s\S]*?\n \}/)[0];
const defaults = {reaction:'',resultQueue:['win'],mode:'idle',grounded:()=>true,vy:0,
  rage:0,happy:0,eat:0,held:false,thrown:false,toyKind:'',carrying:false,toyHeld:false,reach:''};
function ready(overrides) { return vm.runInNewContext(code+'\nreactionReady()', {...defaults,...overrides}); }
for(const mode of ['idle','walk','sleep','look']) assert.equal(ready({mode}),true,mode);
for(const mode of ['jump','fly','fall','climb','push','crouch','land','run','parkourRun','slide','wake','rage','sulk'])
  assert.equal(ready({mode}),false,mode);
for(const overrides of [{grounded:()=>false},{vy:5},{held:true},{thrown:true},{toyKind:'fish'},
  {carrying:true},{toyHeld:true},{reach:'ball'},{rage:1},{happy:1},{eat:1},{reaction:'loss'},{resultQueue:[]}])
  assert.equal(ready(overrides),false,JSON.stringify(overrides));
console.log('OK: passive reactions; physics and toy guards');

const enqueue=qml.match(/function enqueueResult\(kind, front\) \{[\s\S]*?\n \}/)[0];
const context=vm.createContext({resultQueue:[]});
vm.runInContext(enqueue+'\nfor(let i=0;i<20;i++) enqueueResult(i);',context);
assert.deepEqual(Array.from(context.resultQueue),[12,13,14,15,16,17,18,19]);
vm.runInContext('enqueueResult("win",true)',context);
assert.deepEqual(Array.from(context.resultQueue),['win',12,13,14,15,16,17,18]);
console.log('OK: bounded reaction queue and interrupted-event priority');
