const fs=require('fs'), vm=require('vm'), assert=require('assert/strict');
const qml=fs.readFileSync('shell.qml','utf8');
const code=qml.match(/function danceSlot\(seconds\) \{[\s\S]*?\n \}/)[0];
const context=vm.createContext({});
vm.runInContext(code,context);
for(let n=0;n<900;n++){
    const expected=n%300<240 && n%60<10;
    assert.equal(context.danceSlot(n),expected,n);
}
for(let offset=0;offset<600;offset++){
    let count=0;
    for(let n=offset;n<offset+300;n++) if(context.danceSlot(n)) count++;
    assert.equal(count,40);
}
assert(!context.danceSlot(-1));
assert(!context.danceSlot(10));
assert(context.danceSlot(60));
assert(!context.danceSlot(240));
const guard=qml.match(/function passiveLife\(\) \{[\s\S]*?\n \}/)[0];
const base={reaction:'',resultQueue:[],grounded:()=>true,vy:0,held:false,thrown:false,toyKind:'',carrying:false,toyHeld:false,reach:'',rage:0,happy:0,eat:0,sulk:0,mode:'idle'};
const check=overrides=>vm.runInNewContext(guard+'\npassiveLife()', {...base,...overrides});
assert(check({}));
for(const overrides of [{mode:'jump'},{mode:'sleep'},{held:true},{toyKind:'ball'},{rage:1},{reaction:'win'},{resultQueue:['loss']},{grounded:()=>false}])assert(!check(overrides));
console.log('OK: 10 second dance slots, 40 seconds per rolling five minutes, physics guards');
