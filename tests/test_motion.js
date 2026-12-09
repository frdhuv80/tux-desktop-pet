const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const m=vm.createContext({});vm.runInContext(fs.readFileSync('motion.js','utf8'),m);
function simulate(hz,jitter=false){let rem=0,x=0,y=0,vy=-430,phase=0,steps=0,elapsed=0;while(elapsed<1-1e-9){let dt=Math.min(1-elapsed,1/hz*(jitter?(steps%3===0?1.7:.75):1));elapsed+=dt;let b=m.clockBudget(dt,rem);rem=b.remainder;for(let i=0;i<b.steps;i++){vy=Math.min(1800,vy+720*m.fixedDt);x+=115*m.fixedDt;y+=vy*m.fixedDt;phase=m.advanceGait(phase,'walk',65*m.fixedDt);steps++}}return {x,y,vy,phase,steps}}
let ref=simulate(60);for(let hz of [15,20,30,60,90,120,144,240])for(let j of [false,true]){let r=simulate(hz,j);assert.equal(r.steps,60);for(let k of ['x','y','vy','phase'])assert(Math.abs(r[k]-ref[k])<1e-7,[hz,k]);}
assert.equal(m.clockBudget(5,0).steps,0);assert.equal(m.clockBudget(-1,0).steps,0);assert.equal(m.restorePosition(1800,900,800,500,900,true,false).x,672);assert.equal(m.restorePosition(200,500,1200,800,500,false,false).y,800);assert.equal(m.restorePosition(200,250,1200,800,500,false,false).y,250);
let p=0,seen=new Set();for(let i=0;i<240;i++){p=m.advanceGait(p,'walk',65/60);seen.add(m.gaitIndex(p,7))}assert.equal(seen.size,7);
console.log('PASS motion: 15–240 Hz and jitter, legacy air arc, fixed timestep, gait, suspend/resume');
const qml=fs.readFileSync('shell.qml','utf8');
function extract(n){return qml.match(new RegExp('function '+n+'\\([^)]*\\) \\{[\\s\\S]*?\\n \\}'))[0]}
const w=vm.createContext({});vm.runInContext(fs.readFileSync('wardrobe.js','utf8'),w);const c=vm.createContext({Wardrobe:w});for(const n of ['danceSlot','workSlot','slotFor','changedOutfit'])vm.runInContext(extract(n),c);
for(let offset=0;offset<300;offset++){let dance=0,work=0;for(let i=0;i<300;i++)if(c.danceSlot(offset+i))dance++;for(let i=0;i<180;i++)if(c.workSlot(offset+i))work++;assert.equal(dance,40);assert.equal(work,30)}
let outfit={};for(let k of ['crown','glasses','scarf','headphones'])outfit=c.changedOutfit(outfit,k);assert.equal(Object.keys(outfit).length,4);outfit=c.changedOutfit(outfit,'cap');assert.equal(outfit.head,'cap');assert.equal(outfit.neck,'scarf');
console.log('PASS actual QML slot replacement and timed work/dance');
let ready=extract('reactionReady');let defaults={reaction:'',resultQueue:['win'],mode:'idle',grounded:()=>true,vy:0,rage:0,happy:0,eat:0,held:false,thrown:false,toyKind:'',carrying:false,toyHeld:false,reach:''};for(let mode of ['idle','walk','sleep','look','jump','fly','fall','climb','push','crouch','land','run','slide','wake','rage','sulk'])assert.equal(vm.runInNewContext(ready+'\nreactionReady()', {...defaults,mode}),['idle','walk','sleep','look'].includes(mode),mode);
console.log('PASS actual QML reaction guards: passive states only');
const panel=fs.readFileSync('WardrobePanel.qml','utf8');const code=panel.match(/function rawPreview\(\) \{[\s\S]*?\n    \}/)[0];
const pv=vm.createContext({reactionTicks:0,previewMode:'Idle',previewTime:0});vm.runInContext(code,pv);
for(let mode of ['Idle','Walk','Run','Jump','Fall','Fly','Climb','Sleep','Dance','Work','Laugh','Victory']){pv.previewMode=mode;for(let i=0;i<150;i++){pv.previewTime=i/30;let f=pv.rawPreview();if(!['Laugh','Victory'].includes(mode))assert(fs.existsSync(f),[mode,i,f]);for(let key of ['crown','glasses','scarf','headphones','cap','hat','bowtie']){const tile=w.frameTile(f,key);assert(tile&&fs.existsSync(tile.source),[mode,i,key]);}}}
console.log('PASS actual panel preview frame and outfit mapping for all twelve preview modes');
