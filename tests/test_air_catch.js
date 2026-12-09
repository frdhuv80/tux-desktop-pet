// Exercise actual QML handlers using deterministic pointer events.
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const q=fs.readFileSync('shell.qml','utf8').split('id:petMouse;')[1].split('\n }}')[0];
const cut=(a,b)=>q.slice(q.indexOf(a)+a.length,q.indexOf(b,q.indexOf(a)+a.length)).trim();
function setup(mode='fly',thrown=true){
 let now=1000;const w={mode,thrown,held:false,px:100,py:100,vx:900,vy:-200,rage:0,escapeLock:0,width:1200,leftX:0,rightX:1072,floorY:800,throwCount:0,mood:0,grounded:()=>mode==='idle',state(s){this.mode=s},petting(){this.petted=true},grabNearbyWall(){return false},angry(){this.rage=10;this.held=false}};
 const c=vm.createContext({win:w,pet:{parent:{}},Qt:{LeftButton:1,RightButton:2,MiddleButton:4},mapToItem:(a,x,y)=>({x,y}),Date:{now:()=>now},console,lx:0,ly:0,ox:0,oy:0,stamp:0,samples:0,travel:0,clickPending:false,airCatch:false});
 vm.runInContext('function beginGrip()'+cut('function beginGrip()','onPressed:')+'\nvar press='+cut('onPressed:','onPositionChanged:')+';var move='+cut('onPositionChanged:','onReleased:')+';var release='+cut('onReleased:','onCanceled:')+';',c);
 return {c,w,press:(x=150,y=150)=>c.press({x,y,button:1}),move:(x,y,dt)=>{now+=dt;c.move({x,y,buttons:1})},release:(dt=0)=>{now+=dt;c.release({button:1})}};
}
for(const mode of ['fly','fall','jump']){const t=setup(mode);t.press();assert(t.w.held&&!t.c.clickPending);assert.equal(t.w.px,100);t.move(152,150,5);assert.equal(t.w.px,102);t.move(180,140,8);assert.equal(t.w.px,130);t.release();assert(t.w.thrown&&!t.w.held);assert(t.w.vx>180)}
let t=setup();t.press();t.move(175,150,8);t.release();assert(t.w.thrown);assert.equal(t.w.vx,1900);
t=setup();t.press();t.release();assert(!t.w.thrown&&!t.w.held);assert.equal(t.w.vx,0);
t=setup();t.press();t.move(180,150,8);t.release(160);assert(!t.w.thrown);
t=setup('idle',false);t.press();assert(t.c.clickPending&&!t.w.held);t.move(152,150,5);assert(t.c.clickPending);t.release();assert(t.w.petted);
t=setup('idle',false);t.press();t.move(170,150,20);assert(t.w.held);t.move(200,150,20);t.release();assert(t.w.thrown);
console.log('PASS immediate airborne catch, first movement, rethrow, stationary release, stale velocity and ground click/drag');
