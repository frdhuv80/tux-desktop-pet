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

const companion=qml.match(/function companionStep\(dt\) \{[\s\S]*?\n \}/)[0];
const pet=vm.createContext({lifeSettings:{companion:true,performance:false},companionX:100,companionY:500,companionVy:0,companionPhase:0,companionAction:'idle',companionPetUntil:0,companionJumpAt:5,companionReaction:'',companionReactionTime:0,floorY:500,rightX:800,clock:10,px:255,leftward:false,mode:'idle',toyKind:'',toyX:0,carrying:false,toyHeld:false});
vm.runInContext(companion+'\ncompanionStep(0.016)',pet);
assert(pet.companionVy<0);
for(let i=0;i<60;i++)vm.runInContext('companionStep(0.016)',pet);
assert.equal(pet.companionY,500);assert.equal(pet.companionVy,0);
pet.companionReaction='win';pet.companionReactionTime=0;
vm.runInContext('companionStep(0.016)',pet);
assert.equal(pet.companionReaction,'win');
pet.lifeSettings.companion=false;
vm.runInContext('companionStep(0.016)',pet);
assert.equal(pet.companionReaction,'');
console.log('OK: companion jump, landing, reaction, disable reset');

const work=qml.match(/function workSlot\(seconds\) \{[\s\S]*?\n \}/)[0];
vm.runInContext(work,context);
assert(!context.workSlot(-1));
assert(context.workSlot(0));
assert(context.workSlot(29.999));
assert(!context.workSlot(30));
assert(context.workSlot(180));
for(let offset=0;offset<360;offset++){
    let count=0;
    for(let s=offset;s<offset+180;s++)if(context.workSlot(s))count++;
    assert.equal(count,30);
}
console.log('OK: work animation limited to 30 seconds per 180-second window');


const wear=vm.createContext({});
for(const name of ['slotFor','changedOutfit','outfitLayer']){
    const match=qml.match(new RegExp('function '+name+'\\([^)]*\\) \\{[\\s\\S]*?\\n \\}'));
    assert(match,name);vm.runInContext(match[0],wear);
}
const pick=(o,k)=>JSON.parse(JSON.stringify(wear.changedOutfit(o,k)));
let outfit={};
for(const k of ['crown','glasses','scarf','headphones'])outfit=pick(outfit,k);
assert.deepEqual(outfit,{head:'crown',face:'glasses',neck:'scarf',audio:'headphones'});
outfit=pick(outfit,'cap');assert.deepEqual(outfit,{head:'cap',face:'glasses',neck:'scarf',audio:'headphones'});
outfit=pick(outfit,'scarf');assert(!outfit.neck);
assert.deepEqual(pick(outfit,'none'),{});
for(const n of ['idle0','walk0','walk6','run3','jump2','fly4','v29_carry23','work-12','dance-47']){
    for(const key of ['crown','glasses','scarf'])assert.equal(wear.outfitLayer('frames/'+n+'.png',key),'art/layer-'+key+'-'+n+'.png');
}
for(const n of ['sleep4','climb2','v29_slide2','v29_fan0','laugh-30'])assert.equal(wear.outfitLayer('frames/'+n+'.png','crown'),'');
assert.equal(wear.outfitLayer('frames/walk0.png',undefined),'');
console.log('OK: independent slots, toggling, movement layers and fallback');
