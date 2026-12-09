const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const q=fs.readFileSync('shell.qml','utf8');
const fn=q.match(/function removeHoveredBall\(\) \{[\s\S]*?\n \}/)[0];
for(const hover of [true,false]){const ctx=vm.createContext({ballHovered:hover,toyKind:'ball',carrying:false,toyHeld:true,reach:'give',huntFlight:true,huntAttempts:2,toyVx:100,toyVy:50});vm.runInContext(fn,ctx);assert.equal(ctx.removeHoveredBall(),hover);assert.equal(ctx.toyKind,hover?'':'ball');if(hover){assert.equal(ctx.toyHeld,false);assert.equal(ctx.reach,'');assert.equal(ctx.huntFlight,false);assert.equal(ctx.toyVx,0)}}
assert(q.includes('Keys.onDeletePressed:event=>{event.accepted=win.removeHoveredBall()}'));
assert(q.includes('if(toyHeld&&toyKind==="ball"){reach="";return false}'));
assert(q.includes('if(!carrying&&(!toyHeld||toyKind==="fish")&&pickupDelay<=0'));
assert(q.includes('win.huntFlight=false;win.huntJump=0;win.huntDrop=0;win.toyHeld=false;'));
console.log('PASS toy delete state, held-toy guards, replacement reset (JS/static; not compositor key routing)');
