const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const m=vm.createContext({});vm.runInContext(fs.readFileSync('motion.js','utf8'),m);
function simulate(hz,jitter=false){
 let rem=0,x=0,y=0,vy=-430,phase=0,steps=0,elapsed=0;
 while(elapsed<1-1e-9){
   let dt=Math.min(1-elapsed,1/hz*(jitter?(steps%3===0?1.7:.75):1));
   elapsed+=dt;let b=m.clockBudget(dt,rem);rem=b.remainder;
   for(let i=0;i<b.steps;i++){let a=m.airStep(x,y,115,vy,720,m.fixedDt);x=a.x;y=a.y;vy=a.vy;phase=m.advanceGait(phase,'walk',65*m.fixedDt);steps++}
 }
 return {x,y,vy,phase,steps};
}
const ref=simulate(60);
for(const hz of [20,30,60,90,120,144,240])for(const jitter of [false,true]){
 let r=simulate(hz,jitter);assert.equal(r.steps,120);for(const k of ['x','y','vy','phase'])assert(Math.abs(r[k]-ref[k])<1e-7,[hz,k,r[k],ref[k]]);
}
assert.equal(m.clockBudget(5,0).steps,0);assert.equal(m.clockBudget(-1,0).steps,0);
assert.equal(m.clockBudget(.12,0).steps,14);
assert(Math.abs(ref.y-(-430+360))<1e-7);
let p=0;const seen=new Set();for(let i=0;i<240;i++){p=m.advanceGait(p,'walk',65/120);seen.add(m.gaitIndex(p,7))}
assert.equal(seen.size,7);
assert(m.throwAngularVelocity(700,-300,0)>360);assert(m.throwAngularVelocity(-700,-300,0)<-360);
assert.equal(m.throwAngularVelocity(0,0,0),0);assert.equal(m.recoverAngle(160,.22,.22),0);
assert.equal(m.airborneFrame('jump',.02,-430,false,0),1);
assert.equal(m.airborneFrame('jump',.5,-10,false,0),4);
assert.equal(m.airborneFrame('fall',.5,400,true,0),2);
assert.equal(m.footOffset('frames/walk6.png',true),1);assert.equal(m.footOffset('frames/walk6.png',false),0);
console.log('OK: fixed physics identical at 20–240 Hz with jitter, ballistic arc, gait by distance, directional spin, landing recovery and suspension guard');
const qml=fs.readFileSync('shell.qml','utf8');
assert(qml.includes('stepPhysics(Motion.fixedDt)'));
assert(qml.includes('Motion.airStep(px,py,vx,vy'));
assert(qml.includes('w.y-112'));
assert(qml.includes('Motion.throwAngularVelocity(win.vx,win.vy,ox-64)'));
assert(qml.includes('rotation:win.spinAngle+'));
assert(qml.includes('mirror:sprite.mirror'));
assert(qml.includes('if(mode==="land"){if(age<.22)return;state("idle")'));
console.log('OK: shell uses fixed timestep, coherent window contact, synchronized clothing transform and bounded landing state');

assert.equal(m.footOffset('frames/v29_slide0.png',true),7);
assert.equal(m.footOffset('frames/v29_sulk0.png',true),-7);
assert.equal(m.rotationContactOffset('frames/fall2.png',90,false,100),0);
assert(Number.isFinite(m.rotationContactOffset('frames/fall2.png',179,true,0)));
assert(qml.includes('Math.abs(py-surface())<.5 && Math.abs(vy)<.5'));
console.log('OK: stable grounded contact and rigid-rotation support correction');

assert.equal(m.restorePosition(1800,900,800,500,900,true,false).x,672)
assert.equal(m.restorePosition(1800,900,800,500,900,true,false).y,500)
assert.equal(m.restorePosition(200,500,1200,800,500,false,false).y,800)
assert.equal(m.restorePosition(200,250,1200,800,500,false,false).y,250)
assert(m.restorePosition(200,250,1200,800,500,true,true).reset)
console.log('OK: lost output, smaller display, floor reanchor and active-flight preservation')
