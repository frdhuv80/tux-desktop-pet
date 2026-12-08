import Quickshell
import Quickshell.Wayland
import Quickshell.Io
import QtQuick
ShellRoot {
 PanelWindow {
 id: win
 screen: Quickshell.screens.find(s => s.name === win.monitorName) || Quickshell.screens.find(s => s.name === "HDMI-A-1") || Quickshell.screens[0]
 anchors { top: true; bottom: true; left: true; right: true }
 exclusionMode: ExclusionMode.Ignore
 WlrLayershell.layer: WlrLayer.Overlay
 color: "transparent"
 mask: Region { item: pet; Region { item: toyHit } Region { item: lifeMenu } Region { item: companionPet } }


 property string reaction: ""
 property real reactionTime: 0
 property var resultQueue: []
 // Bound the queue when a long toy or parkour session delays reactions.
 function enqueueResult(kind, front) {
     if(front) {
         if(resultQueue.length>=8)resultQueue.pop()
         resultQueue.unshift(kind)
     } else {
         if(resultQueue.length>=8)resultQueue.shift()
         resultQueue.push(kind)
     }
 }
 function receiveResult(line) {
     if(!lifeSettings.ocr)return
     try {
         var kind=JSON.parse(line).kind
         if(kind==="win" || kind==="loss")enqueueResult(kind)
     } catch(err) { console.warn("TUX: invalid game event",err) }
 }
 Process {
     id: gamewatch
     running: win.profileLoaded && win.lifeSettings.ocr
     command: ["python3", Qt.resolvedUrl("gamewatch.py").toString().replace("file://", "")]
     stdout: SplitParser { onRead: data => win.receiveResult(data) }
 }
 // Local optional features: leave the existing physics and sprite sheets intact.
 property var lifeSettings: ({music:true,battery:true,terminal:true,cursor:true,snow:true,activities:true,sounds:false,performance:false,outfit:{},weather:"none",companion:false,follow_monitor:false,work:true,ocr:true,onboarding_seen:false})
 property bool profileLoaded: false
 property bool musicPlaying: false
 property real musicEpoch: 0
 property bool dancing: false
 property real dancePhase: 0
 property int batteryLevel: -1
 property bool batteryCharging: false
 property string lastTerminalEvent: ""
 property real nextActivityAt: 45
 property bool workFocused: false
 property real workEpoch: -1
 property real workPhase: 0
 property bool workPose: false
 readonly property bool workVisible: workPose && workFocused && lifeSettings.work && !lifeSettings.performance && !menuOpen && passiveLife() && workSlot((Date.now()-workEpoch)/1000)
 property string activity: ""
 property real activityUntil: 0
 property real snowStart: -100
 property real snowX: 0
 property real snowY: 0
 property real snowTargetX: 0
 property real snowTargetY: 0
 property bool menuOpen: false
 property int settingsEpoch: 0
 property int pollEpoch: 0
 property string settingsError: ""
 property var pendingSettings: ({})
 onMenuOpenChanged: if(menuOpen){lifeMenu.page="Wardrobe";lifeMenu.category="All";lifeMenu.guideStep=0;lifeMenu.manualGuide=false}
 property string wardrobeEvent: ""
 property string actualWeather: "none"
 property string monitorName: ""
 property real companionX: 0
 property bool companionLeft: false
 property real companionY: 0
 property real companionPhase: 0
 property string companionAction: "walk"
 property real companionPetUntil: 0
 property real companionVy: 0
 property real companionJumpAt: 8
 property real companionReactionTime: 0
 property string companionReaction: ""
 property string lifePath: Qt.resolvedUrl("life.py").toString().replace("file://", "")
 function accessoryFit(key) { return [0,0,128,128] }
 function slotFor(key) {
     return ({hat:"head",cap:"head",crown:"head",glasses:"face",scarf:"neck",bowtie:"neck",headphones:"audio"})[key] || ""
 }
 function changedOutfit(current,key) {
     if(key==="none")return {}
     var slot=slotFor(key)
     var next=Object.assign({},current)
     if(slot){if(next[slot]===key)delete next[slot];else next[slot]=key}
     return next
 }
 function outfitLayer(raw,key) {
     if(!slotFor(key))return ""
     var name=raw.split("/").pop().replace(/\.png$/,"")
     if(/^(?:(?:idle|blink|petlove|v29_chew|v29_sulk|v29_stretch|walk|v29_carry|run|jump|fall|fly)[0-9]+|sleep[01]|(?:work|dance)-[0-9]{2})$/.test(name))
         return "art/layer-"+key+"-"+name+".png"
     return ""
 }
 property var outfitOrder: ["neck","face","audio","head"]
 function chooseAccessory(key) {setLife("outfit",changedOutfit(lifeSettings.outfit,key))}
 function equipped(key) {return key==="none"?Object.keys(lifeSettings.outfit).length===0:lifeSettings.outfit[slotFor(key)]===key}
 function workSlot(seconds) {
     return seconds>=0 && seconds%180<30
 }
 function danceSlot(seconds) {
     if(seconds<0)return false
     var cycle=seconds%300
     return cycle<240 && cycle%60<10
 }
 function passiveLife() {
     return !reaction && !resultQueue.length && grounded() && Math.abs(vy)<.5
         && !held && !thrown && !toyKind && !carrying && !toyHeld && !reach
         && rage<=0 && happy<=0 && eat<=0 && sulk<=0
         && (mode==="idle" || mode==="walk" || mode==="look")
 }
 function applyLife(line) {
     try {
         var d=JSON.parse(line)
         if(!lifeSet.running && Object.keys(pendingSettings).length===0 && pollEpoch===settingsEpoch)lifeSettings=d.settings
         actualWeather=d.weather_mode||"none"
         workFocused=!!d.working
         if(workFocused && workEpoch<0)workEpoch=Date.now()
         if(workFocused && workEpoch>=0 && workSlot((Date.now()-workEpoch)/1000) && mode==="sleep" && grounded() && !held && rage<=0 && !lifeSettings.performance && lifeSettings.work){quiet=0;state("wake")}
         if(d.wardrobe && d.wardrobe!==wardrobeEvent){
             wardrobeEvent=d.wardrobe
             menuOpen=!menuOpen
         }
         var justCharged=!batteryCharging && d.battery.charging && batteryLevel>=0
         batteryLevel=d.battery.level
         batteryCharging=d.battery.charging
         if(justCharged && mode==="sleep" && grounded() && !held && rage<=0){quiet=0;state("wake")}
         if(!profileLoaded){mood=d.mood;profileLoaded=true}
         if(d.playing && musicEpoch===0)musicEpoch=Date.now()
         musicPlaying=!!d.playing
         if(d.terminal && d.terminal.id!==lastTerminalEvent){
             // Don't replay commands executed before this pet was started.
             if(lastTerminalEvent || profileLoadedAt<d.terminal.time*1000)enqueueResult(d.terminal.kind)
             lastTerminalEvent=d.terminal.id
         }
     } catch(e) { console.warn("TUX life:",e) }
 }
 property real profileLoadedAt: 0
 Component.onCompleted: { profileLoadedAt=Date.now(); console.log("Tux Desktop Pet 1.4-dev started") }
 Process {
     id: lifePoll
     command: ["python3",win.lifePath]
     stdout: StdioCollector { onStreamFinished: win.applyLife(text) }
 }
 Timer { interval: win.lifeSettings.performance?5000:1500; running:true; repeat:true; triggeredOnStart:true; onTriggered: if(!lifePoll.running && !lifeSet.running && Object.keys(win.pendingSettings).length===0){win.pollEpoch=win.settingsEpoch;lifePoll.running=true} }
 Process { id: lifeSave; command: ["python3",win.lifePath,"mood",String(Math.round(win.mood))] }
 Timer { interval: 10000; repeat:true; running:win.profileLoaded; onTriggered: if(!lifeSave.running)lifeSave.running=true }
 Process {
     id: lifeSet
     onExited: (code,status) => {
         win.settingsEpoch++
         if(code!==0)win.settingsError="Could not save settings. Please try again."
         else win.settingsError=""
         Qt.callLater(win.flushSettings)
     }
 }
 Process { id: lifeSound }
 function flushSettings() {
     if(lifeSet.running || !Object.keys(pendingSettings).length)return
     var changes=pendingSettings;pendingSettings={}
     lifeSet.command=["python3",lifePath,"patch",JSON.stringify(changes)];lifeSet.running=true
 }
 function setLife(key,value) {
     if(!profileLoaded || JSON.stringify(lifeSettings[key])===JSON.stringify(value))return
     settingsEpoch++
     settingsError=""
     var copy=Object.assign({},lifeSettings);copy[key]=value;lifeSettings=copy
     var pending=Object.assign({},pendingSettings);pending[key]=value;pendingSettings=pending
     flushSettings()
 }
 function playSound(kind) {
     if(lifeSettings.sounds && !lifeSound.running){lifeSound.command=["python3",lifePath,"sound",kind];lifeSound.running=true}
 }
 function companionStep(dt) {
     if(!lifeSettings.companion){companionReaction="";companionVy=0;companionY=floorY;return}
     companionPhase+=dt
     companionX=Math.max(0,Math.min(rightX,companionX))
     if(companionY<floorY || companionVy<0){
         companionVy+=720*dt;companionY+=companionVy*dt
         if(companionY>=floorY){companionY=floorY;companionVy=0}
         else {companionAction=companionVy<0?"jump":"fall";return}
     }
     companionY=floorY
     if(companionReaction){
         companionReactionTime+=dt
         if(companionReactionTime>=(companionReaction==="win"?94/30:5))companionReaction=""
         else return
     }
     if(clock<companionPetUntil){companionAction="look";return}
     var target=Math.max(0,Math.min(rightX,px+(leftward?155:-155)))
     if(toyKind!=="" && !carrying && !toyHeld)target=Math.max(0,Math.min(rightX,toyX-64))
     var delta=target-companionX
     if(Math.abs(delta)>18){
         companionLeft=delta<0;companionAction="walk";companionX+=Math.sign(delta)*Math.min(Math.abs(delta),80*dt)
     } else if(mode==="sleep")companionAction="sleep"
     else if(clock>=companionJumpAt && !lifeSettings.performance){
         companionJumpAt=clock+12+Math.random()*14;companionVy=-250;companionAction="jump"
     }else companionAction=Math.floor(companionPhase/8)%2?"idle":"look"
 }
 function lifeStep(dt) {
     workPose=workFocused && workEpoch>=0 && workSlot((Date.now()-workEpoch)/1000)
         && lifeSettings.work && !lifeSettings.performance && !menuOpen && passiveLife()
     if(workPose){
         dancing=false;dancePhase=0;activity="";workPhase+=dt;vx=0;vy=0;state("idle");quiet=0;return true
     }
     workPhase=0
     dancing=musicPlaying && lifeSettings.music && !lifeSettings.performance
         && musicEpoch>0 && danceSlot((Date.now()-musicEpoch)/1000) && passiveLife()
     if(dancing){
         dancePhase+=dt;vx=0;vy=0;state("idle");quiet=0;return true
     }
     dancePhase=0
     if(!lifeSettings.activities || lifeSettings.performance || !passiveLife())activity=""
     else if(clock>activityUntil)activity=""
     if(!activity && lifeSettings.activities && !lifeSettings.performance && passiveLife() && clock>=nextActivityAt){
         activity="feed"
         activityUntil=clock+3;nextActivityAt=clock+90+Math.random()*90
     }
     if(activity){vx=0;quiet=0;state("idle");return true}
     if(lifeSettings.cursor && passiveLife() && cursorValid && !platformId && mode==="look" && age>.6){
         var dx=cursorX-px-64
         if(Math.abs(dx)>55 && Math.abs(dx)<180 && Math.abs(cursorY-py-64)<100){
             leftward=dx<0;vx=(mood<0?-1:1)*(leftward?-1:1)*65
             leftward=vx<0;state("walk");nextAction=.5
         }
     }
     if(lifeSettings.snow && !lifeSettings.performance && rage>0 && cursorValid && clock-snowStart>2.5){
         snowStart=clock;snowX=px+64;snowY=py+50;snowTargetX=cursorX;snowTargetY=cursorY
     }
     return false
 }
 property var platforms: []
 property real cursorX: 0
 property real cursorY: 0
 property real toyX: 0
 property real toyY: 0
 property bool toyHeld: false
 property real pickupDelay: 0
 property real carryTime: 0
 property real huntDrop: 0
 property real huntJump: 0
 property int huntAttempts: 0
 property real huntAnchorX: -9999
 property real huntAnchorY: -9999
 property string reach: ""
 property real reachStart: 0
 property real reachSpeed: 0
 property real reachTime: 0
 property real mouthX: px+(leftward?42:86)
 property real mouthY: py+58
 property real toyVy: 0
 property string toyKind: ""
 property string toyId: ""
 property bool carrying: false
 property string platformId: ""
 property real mood: 0
 property real sulk: 0
 property real eat: 0
 property real slide: 0
 property real toyVx: 0
 property real toyAge: 0
 property real curiosity: 0
 property real parkourCooldown: 0
 property int routine: 0
 property real lookCooldown: 0
 property real slideDirection: 1
 property real parkourTime: 0
 property real cursorPreviousX: 0
 property real cursorPreviousY: 0
 property bool cursorValid: false
 property real toyFloor: floorY+95
 function grounded(){return Math.abs(py-surface())<2 && vy>=0}
 function choosePlatform(){var best=null;var score=1e9;for(var i=0;i<platforms.length;i++){var w=platforms[i];var edge=wallLeft?w.x:w.x+w.w;var dist=Math.abs(edge-(wallLeft?0:width));if(w.y<100||w.y>floorY+90||dist>850)continue;var v=dist+Math.abs(w.y-100-py);if(v<score){score=v;best=w}}return best}

 Process { id: world; command: ["python3", Qt.resolvedUrl("toy.py").toString().replace("file://", ""), "--world", win.lifeSettings.follow_monitor && win.passiveLife() && !win.menuOpen ? "follow" : (win.monitorName || "default")]; stdout: StdioCollector { onStreamFinished: { try { var d=JSON.parse(text); if(d.windows){
 if(d.monitor && d.monitor!==win.monitorName && (!win.monitorName || (win.lifeSettings.follow_monitor && win.passiveLife() && !win.menuOpen))){
     if(win.monitorName){win.platformId="";win.vx=0;win.vy=0;win.ready=false;win.px=100}
     win.monitorName=d.monitor
 } 
 if(d.monitor && win.monitorName!==d.monitor){if(!Quickshell.screens.some(s=>s.name===win.monitorName)){win.monitorName=d.monitor;win.platformId="";win.ready=false;win.px=100;win.vx=0;win.vy=0}else return}
 win.platforms=d.windows;win.cursorValid=true;win.cursorX=d.x;win.cursorY=d.y; if(d.toy&&String(d.toy.id)!==win.toyId){win.toyId=String(d.toy.id);win.reach="";win.toyKind=d.toy.kind;win.toyX=Math.max(15,Math.min(win.width-15,d.toy.x-d.ox));win.toyY=Math.max(15,Math.min(win.floorY+90,d.toy.y-d.oy));win.toyVy=0;win.toyVx=d.toy.kind==="ball"?(d.toy.x-d.ox>win.width/2?-260:260):0;win.toyAge=0;win.huntAttempts=0;win.huntAnchorX=-9999;win.toyHeld=false;win.pickupDelay=.4;win.carrying=false;win.quiet=0;if(win.mode==="sleep")win.state("wake")}} } catch(e){} } } }
 Timer { interval: win.carrying || win.toyHeld ? 110 : win.lifeSettings.performance ? 650 : 350; running:true; repeat:true; triggeredOnStart:true; onTriggered: if(!world.running)world.running=true }
 function gapJump(dt){
 if(!platformId || Math.abs(vx)<15 || huntDrop>0)return false;
 var current=platforms.find(p=>p.id===platformId);if(!current)return false;
 var dir=vx>0?1:-1;var center=px+64;var edge=dir>0?current.x+current.w:current.x;
 if((edge-center)*dir>Math.max(30,Math.abs(vx)*dt+12))return false;
 var best=null;var bestDist=1e9;
 for(var i=0;i<platforms.length;i++){var p=platforms[i];if(p.id===platformId||p.w<30)continue;
 var near=dir>0?p.x:p.x+p.w;var far=dir>0?p.x+p.w:p.x;var gap=(near-edge)*dir;var rise=current.y-p.y;
 if(gap>220||(far-edge)*dir<12||rise>110||rise< -120||p.y<100)continue;
 var dest=Math.max(p.x+15,Math.min(p.x+p.w-15,edge+dir*(Math.max(0,gap)+35)));var dist=(dest-center)*dir;
 if(dist>0&&dist<bestDist){bestDist=dist;best={x:dest,y:p.y-100};}}
 if(!best)return false;
 var launch=-Math.max(360,Math.sqrt(1440*Math.max(0,py-best.y)+14400));var delta=best.y-py;var t=(-launch+Math.sqrt(launch*launch+1440*delta))/720;
 if(!isFinite(t)||t<=0)return false;
 platformId="";leftward=dir<0;vx=(best.x-center)/t;vy=launch;huntFlight=toyKind!=="";state("jump");return true;
 }
 function surface(){for(var i=0;i<platforms.length;i++){var p=platforms[i];if(p.id===platformId&&px+64>=p.x&&px+64<=p.x+p.w)return p.y-100}return floorY}
 property bool huntFlight: false
 // Only elevated handoffs and fish use this jump.
 function startReach(targetX,targetY) {
     if(Math.abs(targetX-px-64)>22)leftward=targetX<px+64
     reach=carrying ? "give" : "fish"
     reachStart=py
     reachTime=0
     reachSpeed=Math.sqrt(1440*Math.max(30,mouthY-targetY+18))
     vx=Math.max(-300,Math.min(300,(targetX-mouthX)/(reachSpeed/720)))
     vy=-reachSpeed
     huntFlight=false
     platformId=""
     thrown=false
     state("jump")
 }
 function trackReach(dt,targetX,targetY) {
     reachTime+=dt
     var dx=targetX-mouthX, dy=targetY-mouthY
     var atEdge=targetX<32 || targetX>width-32
     if(reachStart-py>=6 && reachTime>=.05 && Math.abs(dx)<(atEdge?39:22) && Math.abs(dy)<20) {
         var gave=reach==="give"
         toyKind="";carrying=false;toyHeld=false;reach=""
         if(gave)petting()
         else {eat=3.2;mood=Math.min(10,mood+2)}
         return
     }
     if(grounded() && vy>=0){reach="";huntJump=.12;return}
     vx+=(Math.max(-360,Math.min(360,dx*7))-vx)*Math.min(1,dt*8)
 }
 function toys(dt){
 if(!toyKind){reach="";return false}
 toyAge+=dt;if(toyAge>60&&!toyHeld&&!carrying&&!reach){toyKind="";carrying=false;return false}
 pickupDelay=Math.max(0,pickupDelay-dt);
 
 if(carrying){carryTime+=dt;if(!reach&&cursorY>=mouthY&&carryTime>1.2&&Math.random()<dt*.16){carrying=false;toyX=px+(leftward?38:90);toyY=py+57;toyVx=vx*.6;toyVy=-90;pickupDelay=.55}}
 if(!carrying&&!toyHeld){var oldToyY=toyY;var bounce=toyKind==="ball"?.72:.32;toyVy+=850*dt;toyY+=toyVy*dt;toyX+=toyVx*dt;
 if(toyX<15||toyX>width-15){toyX=Math.max(15,Math.min(width-15,toyX));toyVx*=-bounce}
 if(toyY<15){toyY=15;toyVy=Math.abs(toyVy)*bounce}
 var ground=toyFloor;for(var i=0;i<platforms.length;i++){var w=platforms[i];var top=w.y-14;if(toyX>w.x&&toyX<w.x+w.w&&oldToyY<=top+.5&&toyY>=top&&toyVy>=0)ground=Math.min(ground,top)}
 if(toyY>=ground){toyY=ground;toyVy=toyVy>75?-toyVy*bounce:0;toyVx*=Math.exp(-5*dt)}}
 if(rage>0||held||happy>0||eat>0)return false;
 quiet=0;if(mode==="sleep"){state("wake");return true}if(mode==="wake"&&age<2.1)return true;
 var dest=carrying?cursorX:toyX;var destY=carrying?cursorY:toyY;
 var dx=dest-mouthX,dy=destY-mouthY; var centerDx=dest-(px+64);
 if(reach){trackReach(dt,dest,destY);return false}
 var delivery=carrying && cursorValid && cursorX>=0 && cursorX<=width && cursorY>=0 && cursorY<=height
 var fishing=!carrying && toyKind==="fish" && pickupDelay<=0
 var highTarget=(delivery || fishing) && destY < (delivery ? mouthY : mouthY)
 if(highTarget && grounded()){
     if(Math.abs(centerDx)>95){
         leftward=centerDx<0;vx=Math.max(-240,Math.min(240,centerDx*5))
         if(gapJump(dt))return false
         px=Math.max(leftX,Math.min(rightX,px+vx*dt));state("run");return true
     }
     if(huntJump>0){vx=0;return true}
     startReach(dest,destY);return false
 }
 if(carrying && platformId && destY>py+120){platformId="";huntFlight=false;huntDrop=1.1;vx=Math.max(-220,Math.min(220,centerDx*3));vy=100;state("fall");return false;}
 if(Math.hypot(dest-huntAnchorX,destY-huntAnchorY)>100){huntAttempts=0;huntAnchorX=dest;huntAnchorY=destY;}
 if(carrying&&grounded()&&Math.abs(centerDx)<45&&Math.abs(dy)<85){carrying=false;toyKind="";petting();return true;}
 if(!carrying&&pickupDelay<=0&&(Math.hypot(dx,dy)<32||(!toyHeld&&grounded()&&Math.abs(centerDx)<=48&&dy>=-32&&dy<=48))){toyHeld=false;vx*=.3;if(toyKind==="fish"){toyKind="";eat=3.2;mood=Math.min(10,mood+2)}else{carrying=true;carryTime=0;toyAge=0}return false}
 if(carrying&&grounded()&&Math.hypot(dx,dy)<45){carrying=false;toyKind="";petting();return true}
 if(huntFlight){if(grounded()&&mode!=="jump"&&mode!=="fly"&&mode!=="fall")huntFlight=false;else return false}
 if(!carrying && dy < -100 && (dy < -300 || huntAttempts>=3 || mode==="climb")){
 var goalY=Math.max(0,destY-65);var edgeLeft=dest<width/2;var edgeX=edgeLeft?0:width-128;
 if(mode!=="climb"){
 if(!grounded())return false;
 wallLeft=edgeLeft;var delta=edgeX-px;
 if(Math.abs(delta)>8){leftward=delta<0;vx=leftward?-320:320;if(gapJump(dt))return false;px+=Math.sign(delta)*Math.min(Math.abs(delta),320*dt);state("run");return true}
 platformId="";vx=0;vy=0;state("climb");return true;
 }
 px=edgeX;py=Math.max(goalY,py-180*dt);leftward=edgeLeft;
 if(py<=goalY+1){var targetX=Math.max(leftX,Math.min(rightX,dest-64));vx=(targetX-px)/1.0;vy=-360;huntFlight=true;state("jump");}
 return true;
 }
 if(mode==="climb"||mode==="push"){if(dy>35){platformId="";huntDrop=.65;vx=wallLeft?180:-180;vy=100;state("fall")}return false}
 if(!grounded()){vx+=(Math.max(-300,Math.min(300,dx*3))-vx)*Math.min(1,dt*5);return false}
 if(platformId&&dy>55){platformId="";huntDrop=.8;vx=Math.max(-240,Math.min(240,dx*3));vy=90;state("fall");return false}
 if(!carrying&&dy< -55&&dy> -330&&Math.abs(dx)<220&&huntJump<=0&&huntAttempts<3){huntAttempts++;leftward=dx<0;platformId="";vx=Math.max(-280,Math.min(280,dx*2));vy=-Math.min(760,Math.sqrt(1440*Math.max(65,-dy+25)));huntJump=1.8;state("jump");return false}
 if(Math.abs(centerDx)>32){leftward=centerDx<0;vx=Math.max(-240,Math.min(240,centerDx*5));if(gapJump(dt))return false;px=Math.max(leftX,Math.min(rightX,px+vx*dt));state("run");return true}
 if(!carrying&&Math.abs(centerDx)>8)leftward=centerDx<0;
 vx=0;state("idle");
 if(carrying&&grounded()&&!platformId&&Math.abs(centerDx)<45&&Math.abs(dy)<85){carrying=false;toyKind="";petting();}
 return true;
 }
 property real px: 200
 property real py: 0
 property real vx: 0
 property real vy: 0
 property real floorY: Math.max(0,height-112)
 property real rightX: Math.max(0,width-94)
 property real leftX: -34
 property string mode: "idle"
 property real age: 0
 property real quiet: 0
 property real rage: 0
 property real happy: 0
 property real petPhase: 0
 property string resumeMode: "idle"
 property real resumeVx: 0
 property bool petWall: false
 property real detachCooldown: 0
 function petting(){
 if(rage>0||held)return;
 if(happy<=0){resumeMode=mode;resumeVx=vx;petWall=mode==="climb"||mode==="push";petPhase=0;}
 if(mode==="sleep")state("wake");
 happy=5.8;quiet=0;mood=Math.min(10,mood+1);sulk=0;playSound("pet");
 }
 // Pupil centers in the eight 128×128 flight sprites, facing right.
 property var flightEyes: [
     [[99.5,47],[110,45.5]], [[99.5,49.5],[111.5,48]],
     [[90.5,56.5]], [[93,56.5]], [[96,60]], [[95.5,57]],
     [[97,45.5],[110,43.5]], [[100.5,45.5],[111,44]]
 ]
 property real bite: 0
 property real escapeLock: 0
 property int throwCount: 0
 property bool held: false
 property bool leftward: false
 property bool wallLeft: false
 property bool ready: false
 property bool thrown: false
 property real clock: 0
 property real targetY: 200
 property real targetX: 300
 property real lastTick: 0
 property real nextAction: 2
 function state(s) {
     if(mode!==s){
         if(s==="climb"){platformId="";vx=0;vy=0;leftward=wallLeft}
         mode=s;age=0
     }
 }
 function grabNearbyWall() {
     if(px>4 && px<width-132)return false
     wallLeft=px+64<=width/2
     px=wallLeft?0:width-128
     state("climb")
     return true
 }
 function target(){targetX=40+Math.random()*Math.max(1,rightX-80);targetY=40+Math.random()*Math.max(1,floorY-100)}
 function angry(){platformId="";sulk=15;mood=Math.max(-10,mood-2);happy=0;petWall=false;held=false;rage=10;thrown=false;throwCount=0;state("rage");target();vy=-320;quiet=0}
 Timer {interval:16;running:true;repeat:true;onTriggered:win.step()}
 // Only interrupt passive ground animations. Never cancel an airborne/parkour/toy action.
 function reactionReady() {
     return !reaction && resultQueue.length > 0
         && (mode==="idle" || mode==="walk" || mode==="sleep" || mode==="look")
         && grounded() && Math.abs(vy)<.5 && rage<=0 && happy<=0 && eat<=0
         && !held && !thrown && !toyKind && !carrying && !toyHeld && !reach;
 }
 function step(){
 var now=Date.now();var dt=lastTick?Math.min(.04,(now-lastTick)/1000):.016;lastTick=now;clock+=dt;age+=dt;detachCooldown=Math.max(0,detachCooldown-dt);bite=Math.max(0,bite-dt);escapeLock=Math.max(0,escapeLock-dt)
 if(!ready && height>150){py=floorY;ready=true} if(!ready)return
 lookCooldown=Math.max(0,lookCooldown-dt);huntDrop=Math.max(0,huntDrop-dt);huntJump=Math.max(0,huntJump-dt);var wasEating=eat>0;eat=Math.max(0,eat-dt);if(wasEating&&eat===0)petting();parkourCooldown=Math.max(0,parkourCooldown-dt);curiosity=Math.max(0,curiosity-dt);sulk=Math.max(0,sulk-dt);slide=Math.max(0,slide-dt);if(platformId&&surface()===floorY){platformId="";state("fall")}
 // A disappearing platform must not teleport Tux to the floor mid-reaction.
 if(reaction && !held && !grounded()){
     enqueueResult(reaction,true);reaction="";reactionTime=0
     if(py<surface()-.5)state("fall")
 }
 companionStep(dt)
 if(held){reach="";if(reaction)enqueueResult(reaction,true);reaction="";reactionTime=0;if(carrying){carrying=false;toyX=px+64;toyY=py+55;toyVx=vx;toyVy=vy;pickupDelay=.7}platformId="";happy=Math.max(0,happy-dt);return}
 happy=Math.max(0,happy-dt); if(happy>0)quiet=0;else quiet+=dt;if(quiet>15)throwCount=0
 if(happy>0 && rage<=0 && (petWall||py>=surface()-.5)){
 petPhase+=dt;
 if(petWall){px=wallLeft?0:width-128;vx=0;vy=0;}
 else {px=Math.max(leftX,Math.min(rightX,px+vx*dt));vx*=Math.exp(-10*dt);py=surface();vy=0;}
 return;
 }
 if(happy<=0&&petPhase>0){petPhase=0;if(petWall){petWall=false;state("climb")}else if(resumeMode==="walk"||resumeMode==="run"){vx=resumeVx;state(resumeMode)}else state("idle")}
 if(reactionReady()) {
     reaction=resultQueue.shift();reactionTime=0;quiet=0;vx=0;vy=0;state("idle");playSound(reaction);if(lifeSettings.companion && companionY>=floorY && companionVy===0){companionReaction=reaction;companionReactionTime=0}
 }
 if(reaction!==""){reactionTime+=dt;quiet=0;vx=0;vy=0;py=surface();if(reactionTime>=((reaction==="win")?94/30:5)){reaction="";state("idle");age=0;nextAction=.8}else return;}
 if(eat>0&&grounded()&&rage<=0){vx=0;state("idle");return}if(toys(dt))return;
 if(lifeStep(dt))return;
 if(rage>0){
 rage-=dt;state("rage");if(Math.hypot(targetX-px,targetY-py)<100)target()
 var dx=targetX-px,dy=targetY-py,d=Math.max(1,Math.hypot(dx,dy)),k=1-Math.exp(-4*dt);vx+=(dx/d*740-vx)*k;vy+=(dy/d*740-vy)*k
 px+=vx*dt;py+=vy*dt;if(Math.abs(vx)>50)leftward=vx<0
 if(rage<=0){rage=0;state("fall");quiet=0}
 }else if(mode==="climb"){
 px=wallLeft?0:width-128;py-=65*dt;leftward=wallLeft
 var w=choosePlatform();if(w&&age>.5&&py<=w.y-100+35){var dest=Math.max(w.x+25,Math.min(w.x+w.w-25,wallLeft?w.x+55:w.x+w.w-55));vx=(dest-(px+64))/.85;vy=-330;parkourCooldown=5;state("jump");return}if(age>Math.max(5.5,height/65)||py<30){state("push")}
 }else if(mode==="push"){
 if(age>.22){vx=wallLeft?340:-340;vy=-260;leftward=vx<0;state("fly")}
 }else if(mode==="crouch"){
 if(age>.24){vy=-430;vx=leftward?-115:115;state("jump")}
 }else if(mode==="fly"||mode==="fall"||mode==="jump"||py<surface()-.5||vy<0){
 var oldY=py;vy=Math.min(1800,vy+(mode==="fly"?220:720)*dt);px+=vx*dt;py+=vy*dt
 if(mode==="jump"&&vy>=0||mode==="fly"&&age>1.3)state("fall")
 if(vy>0&&!thrown&&huntDrop<=0){for(var j=0;j<platforms.length;j++){var w=platforms[j];var top=w.y-100;if(top>=0&&oldY<=top&&py>=top&&px+64>w.x&&px+64<w.x+w.w){platformId=w.id;py=top;vy=0;vx=0;state("land");return}}}if(py>=floorY){platformId="";py=floorY;if(thrown&&vy>650){angry()}else if(thrown&&vy>220){vy=-vy*.35;vx*=.75;state("fall")}else{vy=0;vx=0;thrown=false;state("land")}}
 }else{
 py=surface();vy=0
 if(mode==="wake" && age<2.1)return
 if(mode==="wake"){state("idle")}
 if(happy>0){vx=0;state("idle");return}
 if(mode==="sleep"){if(age>(new Date().getHours()>=23||new Date().getHours()<6?65:25)){quiet=0;state("wake")}return}
 if(sulk>0){vx=0;leftward=cursorX>px+64;state("sulk");return}if(mode==="sulk"){state("idle");nextAction=.7}
 if(mode==="look"){vx=0;if(Math.abs(cursorX-px-64)>28)leftward=cursorX<px+64;if(age<2)return;lookCooldown=8;state("idle");nextAction=.6}
 if(mode==="idle"&&lookCooldown<=0&&cursorValid&&Math.abs(cursorX-px-64)<180&&Math.abs(cursorY-py-64)<150){state("look");return}
 if(mode==="land"&&age<.22)return
 if(happy<=0&&quiet>((batteryLevel>=0&&batteryLevel<=15&&!batteryCharging)?18:((new Date().getHours()<6||new Date().getHours()>=23)?22:65))+mood*.5){vx=0;state("sleep");return}
 if(mode==="slide"){
 vx*=Math.exp(-1.5*dt);px+=vx*dt;if(px<=leftX||px>=rightX){slide=0;grabNearbyWall();return}if(age>2.2){slide=0;vx=0;state("idle");nextAction=.8}
 }else if(mode==="parkourRun"){
 if(gapJump(dt))return;px+=vx*dt;if(px<=leftX||px>=rightX){wallLeft=px<=leftX;state("climb");return}if(age>width/180+3){state("idle");vx=0}
 }else if(mode==="walk"||mode==="run"){
 if(gapJump(dt))return;px+=vx*dt;if(platformId&&surface()===floorY){platformId="";state("fall");return;}if(px<=leftX||px>=rightX){wallLeft=px<=leftX;state("climb");return}
 if(age>nextAction){if(mode==="run"&&slide>0&&!platformId){state("slide");return}vx=0;state("idle");nextAction=.8+Math.random()*1.5}
 }else if(age>nextAction){
 routine=(routine+1)%5;leftward=Math.random()<.5;nextAction=.9+Math.random()*1.3;
 if(routine===1&&!platformId){leftward=px>width/2;vx=leftward?-240:240;slide=8;nextAction=.8;state("run")}
 else if(routine===2&&!platformId){leftward=px<width/2;vx=leftward?-230:230;state("parkourRun")}
 else if(routine===3&&platformId){vx=(leftward?-1:1)*85;state("walk")}
 else if(routine===4&&!platformId){state("crouch")}
 else{vx=(leftward?-1:1)*65;state("walk")}}

 }
 if(mode!=="climb"&&mode!=="push"){
 if(px<leftX||px>rightX){var impact=Math.abs(vx);px=Math.max(leftX,Math.min(rightX,px));vx=reach?0:-vx*.55;if(thrown&&impact>350){console.log("TUX wall impact",impact);angry()}else if(!reach&&detachCooldown<=0&&rage<=0&&py<floorY-20&&impact>60){wallLeft=px<=leftX;vx=0;vy=0;thrown=false;state("climb")}if(!reach&&Math.abs(vx)>30)leftward=vx<0}
 if(py<(reach ? -64 : 0)){var hit=Math.abs(vy);py=reach ? -64 : 0;vy=Math.abs(vy)*.45;if(thrown&&hit>350)angry()}
 if(py>floorY){py=floorY;if(rage>0)vy=-Math.abs(vy);else{vy=0;vx=0;state("land")}}
 }
 }
 property string anim: mode==="parkourRun"?"run":mode==="slide"?"slide":mode==="sulk"?"sulk":mode==="look"?"blink":mode==="fan"?"fall":mode==="wake"?"sleep":mode==="rage"?"fly":mode==="fall"?"fall":mode==="crouch"||mode==="land"?"jump":mode==="push"?"climb":mode
 property var counts: ({slide:1,sulk:1,blink:4,idle:8,walk:7,run:7,jump:6,fly:8,fall:4,climb:8,sleep:5})
 property int idx: mode==="wake"?Math.max(0,4-Math.floor(age*6)):mode==="sleep"?Math.min(4,Math.floor(age*2)):mode==="crouch"?0:mode==="land"?5:mode==="jump"?Math.min(3,Math.floor(age*10)):mode==="push"?2:Math.floor(age*(mode==="run"?12:mode==="climb"?5:mode==="idle"?3:9))%(counts[anim]||8)
 Item {id: pet;x:win.px;y:win.py;width:128;height:128
 Item {
     anchors.fill: parent
     clip: true
     id: celebration
     visible: win.reaction!==""
     readonly property bool victory: win.reaction==="win"
     readonly property int frame: Math.min(victory?93:149,Math.floor(win.reactionTime*30))
     Image {
         source: parent.victory?"frames/victory-30.png":"frames/laugh-30.png"
         width: 1280; height: parent.victory?1280:1920
         x: -(parent.frame%10)*128
         y: -Math.floor(parent.frame/10)*128
         smooth: false
     }
 }
 Image {id: sprite;visible:!celebration.visible;width:parent.width;height:parent.height;x:win.petWall&&win.petPhase>.25?(win.wallLeft?-32:32):0;y:win.reaction==="win"?-24*Math.abs(Math.sin(win.reactionTime*5)):0;readonly property string rawSource:win.workVisible ? "art/work-"+("0"+(Math.floor(win.workPhase*24)%36)).slice(-2)+".png" : win.dancing&&win.passiveLife() ? "art/dance-"+("0"+(Math.floor(win.dancePhase*24)%48)).slice(-2)+".png" : win.reaction!=="" ? (win.reaction==="win" ? "frames/jump"+[0,1,2,3,4,5][Math.floor(win.reactionTime*9)%6]+".png" : "frames/sleep"+[0,1,2,3,4,3,2,1][Math.floor(win.reactionTime*5)%8]+".png") : win.eat>0 ? "frames/v29_chew"+Math.floor(win.clock*12)%24+".png" : win.carrying&&win.mode!=="climb"&&win.mode!=="jump"&&win.mode!=="fall" ? "frames/v29_carry"+Math.floor(win.clock*12)%24+".png" : win.happy>0&&win.petPhase>.65 ? "frames/petlove"+Math.floor(win.clock*3)%4+".png" : win.happy<=0&&win.mode==="sleep"&&win.age>2 ? "frames/sleep4.png" : win.happy<=0&&win.mode==="sulk" ? "frames/v29_sulk"+Math.floor(win.clock*6)%24+".png" : win.happy<=0&&win.rage<=0&&win.mode==="slide" ? "frames/v29_slide"+Math.floor(win.clock*12)%24+".png" : win.happy<=0&&win.rage<=0&&win.mode==="fan" ? "frames/v29_fan"+Math.floor(win.clock*12)%24+".png" : win.happy<=0&&win.mode==="look" ? "frames/blink"+Math.floor(win.clock*3)%4+".png" : win.happy<=0&&win.mode==="wake"&&win.age>.65 ? "frames/v29_stretch"+Math.floor(win.clock*12)%24+".png" : win.happy>0 && win.petPhase>.65 ? "frames/petlove"+Math.floor(win.clock*4)%4+".png" : win.happy>0 && win.petPhase>.25 ? "frames/sleep"+Math.max(0,2-Math.floor((win.petPhase-.25)*8))+".png" : "frames/"+win.anim+(win.anim==="run"?[0,1,2,4,5,6][win.idx%6]:Math.min(win.idx,(win.counts[win.anim]||1)-1))+".png";source:rawSource;mirror:win.workVisible||win.dancing&&win.passiveLife()?false:win.happy>0&&win.petPhase>.25?false:win.anim==="climb"?!win.wallLeft:win.leftward&&win.anim!=="idle"&&win.anim!=="sleep";fillMode:Image.PreserveAspectFit;smooth:true;cache:true;rotation:win.dancing&&win.passiveLife()?0:win.eat>0?1.2*Math.sin(win.clock*5):win.sulk>0&&win.mode==="sulk"&&win.happy<=0?(win.leftward?-7:7):0;Behavior on rotation {NumberAnimation{duration:140}} transform:Scale{origin.x:64;origin.y:112;yScale:win.dancing&&win.passiveLife()?1:win.mode==="crouch"?.83:win.mode==="wake"&&win.age>.65?1+.035*Math.sin((win.age-.65)*3):1;Behavior on yScale{NumberAnimation{duration:150}}}
     Repeater {
         model:win.outfitOrder
         Image {
             required property string modelData
             anchors.fill:parent;source:win.outfitLayer(sprite.rawSource,win.lifeSettings.outfit[modelData])
             visible:source.toString()!=="";mirror:sprite.mirror;fillMode:Image.PreserveAspectFit;smooth:true;cache:true
         }
     }
 }
 Image {visible:win.carrying;source:"frames/v29_ball.png";width:23;height:23;smooth:true;x:win.leftward?35:78;y:49+.6*Math.sin(win.clock*6);rotation:1.5*Math.sin(win.clock*6)}
 Image {visible:win.eat>0;source:"frames/v29_fish.png";width:26;height:26;smooth:true;x:win.leftward?35:78;y:49;opacity:Math.min(1,win.eat*2);scale:Math.min(1,Math.ceil(win.eat/.8)/4)*(1+.025*Math.sin(win.clock*7));rotation:3*Math.sin(win.clock*7)}
 Repeater {model:3;Text {required property int index;visible:win.mode==="sleep"&&win.happy<=0&&win.age>2;text:"Z";color:"#d9e7ff";font.pixelSize:14+index*4;property real drift:(win.clock*.4+index/3)%1;x:80+drift*25;y:25-drift*45;opacity:Math.sin(drift*Math.PI)}}
 Text {visible:win.bite>0;text:Qt.locale().name.startsWith("ru")?"КУСЬ!":"SNAP!";color:"#ff5040";font.bold:true;font.pixelSize:17;x:win.leftward?5:83;y:22;rotation:Math.sin(win.clock*35)*12}
 Text {visible:win.happy>0&&win.petPhase>.65;text:"♥";color:"#ff75a8";font.pixelSize:24;x:75+8*Math.sin(win.clock*4);y:5-15*((win.clock*0.7)%1);opacity:0.8}
 Image {visible:!win.workVisible&&win.dancing&&win.passiveLife();source:"art/music.png";width:25;height:25;x:95;y:6;fillMode:Image.PreserveAspectFit}
 Text {visible:win.activity==="feed"&&win.passiveLife()&&!win.dancing;text:"FEED ME";color:"white";style:Text.Outline;styleColor:"#222";font.bold:true;font.pixelSize:15;x:35;y:3}
 Image {visible:win.batteryLevel>=0&&win.batteryLevel<=15&&!win.batteryCharging&&win.lifeSettings.battery&&win.reaction==="";source:"art/battery.png";width:24;height:24;x:89;y:4;fillMode:Image.PreserveAspectFit}
 Image {visible:win.batteryLevel>=0&&win.batteryCharging&&win.lifeSettings.battery&&win.reaction==="";source:"art/charge.png";width:24;height:24;x:93;y:5;fillMode:Image.PreserveAspectFit}
 Image {visible:win.actualWeather!=="none"&&win.reaction===""&&win.mode==="idle";source:visible?"art/"+(win.actualWeather==="cold"?"snow":win.actualWeather)+".png":"";width:28;height:28;x:88;y:0;fillMode:Image.PreserveAspectFit}
 Item {id:hitbox;x:0;y:20;width:128;height:108
 MouseArea {anchors.fill:parent;acceptedButtons:Qt.LeftButton|Qt.RightButton|Qt.MiddleButton
 property real lx:0;property real ly:0;property real ox:0;property real oy:0;property real stamp:0;property int samples:0;property real travel:0
 onPressed:m=>{if(m.button===Qt.MiddleButton){win.menuOpen=!win.menuOpen;return}if(m.button===Qt.RightButton){win.petting();return}if(win.rage>0){win.held=false;win.bite=.55;win.escapeLock=1;win.targetX=win.px<win.width/2?win.rightX-20:20;win.targetY=Math.max(20,win.py-240);win.vx=win.px<win.width/2?950:-950;win.vy=-420;return}if(win.escapeLock>0)return;var p=mapToItem(pet.parent,m.x,m.y);lx=p.x;ly=p.y;ox=p.x-win.px;oy=p.y-win.py;stamp=Date.now();samples=0;travel=0;win.thrown=false;win.petWall=false;win.petPhase=0;win.happy=0;win.resumeMode="idle";win.platformId="";win.detachCooldown=1.2;win.held=true;win.quiet=0;win.vx=0;win.vy=0;win.state("fall")}
 onPositionChanged:m=>{if(!win.held)return;var p=mapToItem(pet.parent,m.x,m.y);var now=Date.now();var dt=Math.max(.012,(now-stamp)/1000);var dx=p.x-lx,dy=p.y-ly;if(Math.hypot(dx,dy)<1)return;travel+=Math.hypot(dx,dy);samples++;win.vx=.35*win.vx+.65*Math.max(-1900,Math.min(1900,dx/dt));win.vy=.35*win.vy+.65*Math.max(-1900,Math.min(1900,dy/dt));lx=p.x;ly=p.y;stamp=now;var nx=p.x-ox,ny=p.y-oy;var hit=(nx<=win.leftX&&win.vx< -350)||(nx>=win.rightX&&win.vx>350)||(ny<=0&&win.vy< -350)||(ny>=win.floorY&&win.vy>650);win.px=Math.max(win.leftX,Math.min(win.rightX,nx));win.py=Math.max(0,Math.min(win.floorY,ny));if(hit&&samples>=2&&travel>35){console.log("TUX wall impact",win.vx,win.vy);win.angry()}}

 onReleased:{if(!win.held)return;win.held=false;win.detachCooldown=1.2;win.quiet=0;if(samples<2||travel<12||Date.now()-stamp>140){win.vx=0;win.vy=0}win.thrown=Math.hypot(win.vx,win.vy)>180;if(win.thrown){win.sulk=5;win.mood=Math.max(-10,win.mood-1);win.throwCount++;if(win.throwCount>=4)win.angry()}if(win.rage<=0&&!win.thrown&&win.grabNearbyWall())return;if(win.rage<=0)win.state(win.vy<0?"jump":"fall")}
 onCanceled:{if(win.held){win.held=false;win.detachCooldown=1.2;win.state("fall")}}
 }}
 }
 Item {id:toyHit;visible:win.toyKind!==""&&!win.carrying;width:visible?36:0;height:visible?36:0;x:win.toyX-18;y:win.toyY-18
 Image {anchors.centerIn:parent;source:win.toyKind==="fish"?"frames/v29_fish.png":"frames/v29_ball.png";width:32;height:32;smooth:true;rotation:win.toyHeld?0:Math.max(-35,Math.min(35,win.toyVx/12))}
 MouseArea {anchors.fill:parent;acceptedButtons:Qt.LeftButton;preventStealing:true
 property real lx:0;property real ly:0;property real stamp:0
 onPressed:m=>{var p=mapToItem(toyHit.parent,m.x,m.y);lx=p.x;ly=p.y;stamp=Date.now();win.toyHeld=true;win.huntAttempts=0;win.toyVx=0;win.toyVy=0;win.toyAge=0}
 onPositionChanged:m=>{if(!win.toyHeld)return;var p=mapToItem(toyHit.parent,m.x,m.y);var now=Date.now();var dt=Math.max(.012,(now-stamp)/1000);win.toyVx=.35*win.toyVx+.65*Math.max(-1800,Math.min(1800,(p.x-lx)/dt));win.toyVy=.35*win.toyVy+.65*Math.max(-1800,Math.min(1800,(p.y-ly)/dt));lx=p.x;ly=p.y;stamp=now;win.toyX=Math.max(15,Math.min(win.width-15,p.x));win.toyY=Math.max(15,Math.min(win.toyFloor,p.y))}
 onReleased:{win.toyHeld=false;win.pickupDelay=.35;if(Date.now()-stamp>130){win.toyVx=0;win.toyVy=0}}
 onCanceled:{win.toyHeld=false;win.pickupDelay=.35;win.toyVx=0;win.toyVy=0}
 }}
 // Wardrobe: live controls, not a promotional mockup.
 Rectangle {
     id: lifeMenu
     visible: win.menuOpen
     width: visible ? Math.min(760,win.width-16) : 0
     height: visible ? Math.min(558,win.height-16) : 0
     x: (win.width-width)/2; y: (win.height-height)/2
     radius: 18; color: "#121724"; border.color: "#566287"; z: 50
     clip: true
     property string page: "Wardrobe"
     property string category: "All"
     property int guideStep: 0
     property bool manualGuide: false
     readonly property bool showGuide: win.profileLoaded && (!win.lifeSettings.onboarding_seen || manualGuide)
     function finishGuide(){if(lifeSet.running)return;manualGuide=false;win.setLife("onboarding_seen",true)}
     property var items: [
         {key:"none",name:"None",symbol:"×",category:"All"},
         {key:"glasses",name:"Glasses",symbol:"👓",category:"Face"},
         {key:"headphones",name:"Headphones",symbol:"🎧",category:"Audio"},
         {key:"hat",name:"Top hat",symbol:"🎩",category:"Hats"},
         {key:"cap",name:"Cap",symbol:"🧢",category:"Hats"},
         {key:"crown",name:"Crown",symbol:"👑",category:"Hats"},
         {key:"scarf",name:"Scarf",symbol:"🧣",category:"Neck"},
         {key:"bowtie",name:"Bow tie",symbol:"🎀",category:"Neck"}
     ]
     property var shownItems: items.filter(i=>category==="All" || i.category===category || i.key==="none")
     property var toggles:[
         {key:"ocr",name:"Game screen recognition (OCR)",desc:"Local game capture; switch off to stop automatic OCR"},
         {key:"music",name:"Dance to music",desc:"10 seconds per minute, four minutes out of five"},
         {key:"battery",name:"Battery reactions",desc:"React to battery level and charging"},
         {key:"terminal",name:"Terminal reactions",desc:"React to explicitly reported command results"},
         {key:"cursor",name:"Cursor interaction",desc:"Follow or avoid the pointer depending on mood"},
         {key:"snow",name:"Snowballs",desc:"Throw snowballs during rage mode"},
         {key:"work",name:"Work together",desc:"Type on a laptop for up to 30 seconds per 3 minutes"},
         {key:"activities",name:"Food reminders",desc:"Occasionally asks for a fish"},
         {key:"sounds",name:"Sounds",desc:"Play optional desktop sounds"},
         {key:"performance",name:"Performance mode",desc:"Reduce optional effects and polling"},
         {key:"companion",name:"Second penguin",desc:"Enable a companion"},
         {key:"follow_monitor",name:"Follow across displays",desc:"Move to the monitor under the cursor when idle"}
     ]
     function itemName(key){var v=items.find(i=>i.key===key);return v?v.name:"None"}
     function itemSymbol(key){var v=items.find(i=>i.key===key);return v?v.symbol:"×"}
     component NavButton: Rectangle {
         property string label: ""
         property bool selected: false
         signal activated()
         radius:8;color:selected?"#6950cb":(navMouse.containsMouse?"#292f45":"transparent")
         border.color:selected?"#9b83ff":"transparent"
         height:40
         Text {anchors.fill:parent;anchors.leftMargin:12;verticalAlignment:Text.AlignVCenter;text:parent.label;color:"#f1effa";font.pixelSize:13;font.bold:parent.selected;elide:Text.ElideRight}
         MouseArea {id:navMouse;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:parent.activated()}
     }
     component ActionButton: Rectangle {
         property string label: ""
         property bool active: false
         signal activated()
         radius:8; color:active?"#7251d5":(actionMouse.containsMouse?"#313955":"#242b40")
         border.color:active?"#ac94ff":"#48526d"
         Text {anchors.centerIn:parent;text:parent.label;color:"white";font.pixelSize:12;font.bold:parent.active}
         MouseArea {id:actionMouse;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:parent.activated()}
     }
     // Absorb clicks in the panel, not across the whole screen.
     MouseArea {anchors.fill:parent;acceptedButtons:Qt.AllButtons}
     Rectangle {
         id: titleBar
         x:1;y:1;width:parent.width-2;height:54;radius:17;color:"#1b2134"
         Text {x:20;anchors.verticalCenter:parent.verticalCenter;text:"Tux  /  "+lifeMenu.page;color:"#f5f4ff";font.pixelSize:21;font.bold:true}
         Text {anchors.right:closeButton.left;anchors.rightMargin:15;anchors.verticalCenter:parent.verticalCenter;text:"SUPER + ALT + A";color:"#a1a9c2";font.pixelSize:11;visible:lifeMenu.width>480}
         ActionButton {id:closeButton;anchors.right:parent.right;anchors.rightMargin:12;anchors.verticalCenter:parent.verticalCenter;width:34;height:32;label:"×";onActivated:win.menuOpen=false}
     }
     Rectangle {
         id: sidebar
         x:12;y:64;width:lifeMenu.width>=600?150:108;height:Math.max(0,parent.height-76);radius:12;color:"#181e30"
         Column {
             anchors.fill:parent;anchors.margins:8;spacing:6
             Text {text:"DESKTOP PET";color:"#929ab7";font.pixelSize:10;font.bold:true;leftPadding:6}
             Repeater {
                 model:["Wardrobe","Behaviour","Displays"]
                 NavButton {
                     required property string modelData
                     width:sidebar.width-16;label:modelData;selected:lifeMenu.page===modelData
                     onActivated:lifeMenu.page=modelData
                 }
             }
             NavButton {width:sidebar.width-16;label:"Quick guide";onActivated:{lifeMenu.guideStep=0;lifeMenu.manualGuide=true}}
             Rectangle {width:sidebar.width-16;height:1;color:"#363f57"}
             Text {width:sidebar.width-16;text:"v1.4 · Life";color:"#969fbc";font.pixelSize:11;horizontalAlignment:Text.AlignHCenter}
         }
     }
     Flickable {
         id: wardrobeScroll
         x:sidebar.x+sidebar.width+12;y:64
         width:Math.max(0,lifeMenu.width-x-12);height:Math.max(0,lifeMenu.height-y-12)
         visible:lifeMenu.page==="Wardrobe";clip:true;contentWidth:width;contentHeight:wardrobeColumn.implicitHeight+2
         Column {
             id:wardrobeColumn;width:wardrobeScroll.width;spacing:10
             Rectangle {
                 width:parent.width;height:190;radius:12;border.color:"#3f4867"
                 gradient:Gradient {GradientStop {position:0;color:"#262343"} GradientStop {position:1;color:"#161c2d"}}
                 Item {
                     id: petPreview
                     width:Math.min(164,parent.width*.48);height:164;anchors.left:parent.left;anchors.leftMargin:12;anchors.verticalCenter:parent.verticalCenter
                     Image {anchors.fill:parent;source:"frames/idle0.png";fillMode:Image.PreserveAspectFit;smooth:true}
                     Repeater {
                         model:win.outfitOrder
                         Image {required property string modelData;anchors.fill:parent;source:win.outfitLayer("frames/idle0.png",win.lifeSettings.outfit[modelData]);fillMode:Image.PreserveAspectFit;smooth:true;visible:source.toString()!==""}
                     }
                 }
                 Column {
                     anchors.left:petPreview.right;anchors.right:parent.right;anchors.margins:14;anchors.verticalCenter:parent.verticalCenter;spacing:8
                     Text {width:parent.width;text:"YOUR TUX";font.pixelSize:11;font.bold:true;color:"#b1a0ff"}
                     Text {width:parent.width;text:win.outfitOrder.filter(s=>!!win.lifeSettings.outfit[s]).map(s=>lifeMenu.itemName(win.lifeSettings.outfit[s])).join(" + ")||"None";font.pixelSize:16;font.bold:true;color:"#f5f1ff";wrapMode:Text.Wrap}
                     Text {width:parent.width;text:win.settingsError!==""?win.settingsError:lifeSet.running||Object.keys(win.pendingSettings).length?"Saving...":"One per slot · auto-saved";font.pixelSize:12;color:"#a9b1cd";wrapMode:Text.Wrap}
                     ActionButton {width:Math.min(120,parent.width);height:34;label:"Clear outfit";onActivated:win.chooseAccessory("none")}
                 }
             }
             Text {text:"Accessories";font.pixelSize:17;font.bold:true;color:"#f3f2ff"}
             Flow {
                 width:parent.width;spacing:5
                 Repeater {
                     model:["All","Hats","Face","Neck","Audio"]
                     ActionButton {
                         required property string modelData
                         width:Math.max(48,modelData.length*7+18);height:28;label:modelData;active:lifeMenu.category===modelData
                         onActivated:lifeMenu.category=modelData
                     }
                 }
             }
             Grid {
                 id: itemGrid
                 width:parent.width;columns:Math.max(2,Math.min(4,Math.floor(width/95)));spacing:7
                 Repeater {
                     model:lifeMenu.shownItems
                     Rectangle {
                         required property var modelData
                         width:(itemGrid.width-(itemGrid.columns-1)*itemGrid.spacing)/itemGrid.columns;height:88;radius:9
                         property bool equipped:win.equipped(modelData.key)
                         color:equipped?"#34264f":(tileMouse.containsMouse?"#2b3349":"#20263a")
                         border.color:equipped?"#b095ff":"#404963";border.width:equipped?2:1
                         Item {
                             anchors.horizontalCenter:parent.horizontalCenter;y:3;width:54;height:54
                             Image {anchors.fill:parent;source:"frames/idle0.png";fillMode:Image.PreserveAspectFit}
                             Image {anchors.fill:parent;source:win.outfitLayer("frames/idle0.png",parent.parent.modelData.key);fillMode:Image.PreserveAspectFit;visible:source.toString()!==""}
                         }
                         Text {anchors.left:parent.left;anchors.right:parent.right;anchors.margins:5;y:57;text:parent.modelData.name;color:"#f1efff";font.pixelSize:11;horizontalAlignment:Text.AlignHCenter;elide:Text.ElideRight}
                         Text {anchors.right:parent.right;anchors.top:parent.top;anchors.margins:5;visible:parent.equipped;text:"✓";font.pixelSize:14;font.bold:true;color:"#cfbaff"}
                         MouseArea {id:tileMouse;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:win.chooseAccessory(parent.modelData.key)}
                     }
                 }
             }
         }
     }
     Flickable {
         id: settingsScroll
         x:wardrobeScroll.x;y:wardrobeScroll.y;width:wardrobeScroll.width;height:wardrobeScroll.height
         visible:lifeMenu.page!=="Wardrobe";clip:true;contentWidth:width;contentHeight:settingsColumn.implicitHeight+2
         Column {
             id:settingsColumn;width:settingsScroll.width;spacing:9
             Text {text:lifeMenu.page==="Displays"?"Monitor preferences":"Behaviour & effects";font.pixelSize:19;font.bold:true;color:"#f4f1ff"}
             Text {width:parent.width;visible:lifeMenu.page==="Displays";text:"Current display: "+(win.monitorName||"Default");font.pixelSize:13;color:"#b3bcdb";wrapMode:Text.Wrap}
             Repeater {
                 model:lifeMenu.toggles.filter(t=>lifeMenu.page==="Displays"?t.key==="follow_monitor":t.key!=="follow_monitor")
                 Rectangle {
                     required property var modelData
                     width:settingsColumn.width;height:66;radius:9;color:"#20263a";border.color:"#3a435b"
                     Column {
                         anchors.left:parent.left;anchors.leftMargin:10;anchors.right:toggleTrack.left;anchors.rightMargin:9;anchors.verticalCenter:parent.verticalCenter;spacing:4
                         Text {width:parent.width;text:parent.parent.modelData.name;color:"#f3f1ff";font.pixelSize:13;font.bold:true;wrapMode:Text.Wrap}
                         Text {width:parent.width;text:parent.parent.modelData.desc;color:"#a6afca";font.pixelSize:11;wrapMode:Text.Wrap}
                     }
                     Rectangle {
                         id:toggleTrack;anchors.right:parent.right;anchors.rightMargin:12;anchors.verticalCenter:parent.verticalCenter;width:42;height:24;radius:12;color:win.lifeSettings[parent.modelData.key]?"#8060de":"#414b62"
                         Rectangle {width:18;height:18;radius:9;y:3;x:win.lifeSettings[toggleTrack.parent.modelData.key]?21:3;color:"#f7f3ff";Behavior on x{NumberAnimation{duration:130}}}
                     }
                     MouseArea {anchors.fill:parent;cursorShape:Qt.PointingHandCursor;onClicked:win.setLife(parent.modelData.key,!win.lifeSettings[parent.modelData.key])}
                 }
             }
             Rectangle {
                 visible:lifeMenu.page==="Behaviour";width:parent.width;height:visible?85:0;radius:9;color:"#20263a";border.color:"#3a435b"
                 Column {
                     anchors.fill:parent;anchors.margins:10;spacing:8
                     Text {text:"Weather";color:"#f2efff";font.pixelSize:13;font.bold:true}
                     Flow {
                         width:parent.width;spacing:5
                         Repeater {
                             model:["none","rain","cold","sun","auto"]
                             ActionButton {required property string modelData;width:46;height:27;label:modelData;active:win.lifeSettings.weather===modelData;onActivated:win.setLife("weather",modelData)}
                         }
                     }
                 }
             }
         }
     }
     Rectangle {
         id: guideOverlay
         anchors.fill:parent;radius:18;color:"#ed101522";z:100;visible:lifeMenu.showGuide
         MouseArea {anchors.fill:parent;acceptedButtons:Qt.AllButtons}
         Rectangle {
             width:Math.min(parent.width-24,480);height:Math.min(parent.height-24,400);anchors.centerIn:parent
             radius:16;color:"#20263a";border.color:"#7764b7";clip:true
             Flickable {
                 anchors.fill:parent;anchors.margins:16;clip:true;contentWidth:width;contentHeight:guideContent.implicitHeight
                 Column {
                     id:guideContent;width:parent.width;spacing:10
                     Text {text:"QUICK START  •  "+(lifeMenu.guideStep+1)+" / 3";color:"#b6a3ff";font.pixelSize:12;font.bold:true}
                     Image {anchors.horizontalCenter:parent.horizontalCenter;width:112;height:112;source:"frames/idle0.png";fillMode:Image.PreserveAspectFit}
                     Text {width:parent.width;wrapMode:Text.Wrap;horizontalAlignment:Text.AlignHCenter;color:"#f5f2ff";font.pixelSize:22;font.bold:true;text:["Welcome to Tux!","Dress your penguin","Make it yours"][lifeMenu.guideStep]}
                     Text {width:parent.width;wrapMode:Text.Wrap;horizontalAlignment:Text.AlignHCenter;color:"#c5cce1";font.pixelSize:14;text:["Open the wardrobe with Super + Alt + A (after adding the binding), or middle-click Tux.","Mix headwear, glasses, neckwear and headphones. One per slot. Tap an equipped item to remove it; Clear outfit removes everything.","Behaviour controls music, working, food reminders and local game OCR. You can switch OCR off at any time."][lifeMenu.guideStep]}
                     Row {
                         anchors.horizontalCenter:parent.horizontalCenter;spacing:10
                         ActionButton {width:85;height:36;label:"Skip";onActivated:lifeMenu.finishGuide()}
                         ActionButton {width:120;height:36;active:true;label:lifeMenu.guideStep===2?"Get started":"Next";onActivated:{if(lifeMenu.guideStep<2)lifeMenu.guideStep++;else lifeMenu.finishGuide()}}
                     }
                 }
             }
         }
     }

 }
 Item {
     id:companionPet
     visible:!!win.lifeSettings.companion
     x:win.companionX;y:win.companionY;width:visible?128:0;height:visible?128:0
     Image {anchors.fill:parent;visible:win.companionReaction===""
     source:"frames/"+(win.companionAction==="walk"?"walk"+(Math.floor(win.companionPhase*7)%7):win.companionAction==="sleep"?"sleep4":win.companionAction==="look"?"blink"+(Math.floor(win.companionPhase*3)%4):win.companionAction==="jump"?"jump"+Math.min(3,Math.floor(win.companionPhase*10)%4):win.companionAction==="fall"?"fall"+(Math.floor(win.companionPhase*8)%4):"idle"+(Math.floor(win.companionPhase*3)%8))+".png"
     mirror:win.companionLeft;smooth:true;cache:true;opacity:.96
     }
     Item {
         anchors.fill:parent;clip:true;visible:win.companionReaction!==""
         readonly property bool victory:win.companionReaction==="win"
         readonly property int frame:Math.min(victory?93:149,Math.floor(win.companionReactionTime*30))
         Image {source:parent.victory?"frames/victory-30.png":"frames/laugh-30.png";width:1280;height:parent.victory?1280:1920;x:-(parent.frame%10)*128;y:-Math.floor(parent.frame/10)*128;smooth:false}
     }
     Text {visible:win.clock<win.companionPetUntil;text:"♥";color:"#ff75a8";font.pixelSize:24;x:76;y:6}
     MouseArea {anchors.fill:parent;acceptedButtons:Qt.LeftButton|Qt.RightButton;onClicked:{win.companionPetUntil=win.clock+3;win.playSound("pet")}}
 }
 Rectangle {
     readonly property real flight: (win.clock-win.snowStart)/.55
     visible:win.lifeSettings.snow&&!win.lifeSettings.performance&&flight>=0&&flight<1
     width:13;height:13;radius:7;color:"#e8f6ff"
     x:win.snowX+(win.snowTargetX-win.snowX)*flight
     y:win.snowY+(win.snowTargetY-win.snowY)*flight-45*Math.sin(Math.PI*flight)
 }
 Canvas {id:beams;anchors.fill:parent;visible:win.rage>0;onVisibleChanged:requestPaint();Connections{target:win;function onClockChanged(){if(win.rage>0)beams.requestPaint()}}
 onPaint: {
     var c = getContext("2d");
     c.clearRect(0, 0, width, height);
     if (win.rage <= 0 || win.anim !== "fly") return;

     var end = win.leftward ? 0 : width;
     var eyes = win.flightEyes[Math.min(win.idx, win.counts.fly - 1)];
     for (var i = 0; i < eyes.length; i++) {
         var eye = eyes[i];
         var u = eye[0] / 128;
         if (sprite.mirror) u = 1 - u;
         var x = (sprite.width - sprite.paintedWidth) / 2 + u * sprite.paintedWidth;
         var y = (sprite.height - sprite.paintedHeight) / 2 + eye[1] / 128 * sprite.paintedHeight;
         var origin = sprite.mapToItem(beams, x, y);

         c.beginPath();
         c.moveTo(origin.x, origin.y);
         c.lineTo(end, origin.y + (end - origin.x) * .025 * Math.sin(win.clock * 4));
         c.lineCap = "round";
         c.strokeStyle = "#30ff0000";
         c.lineWidth = 15 + 2 * Math.sin(win.clock * 18);
         c.stroke();
         c.strokeStyle = "#88ff2020";
         c.lineWidth = 6;
         c.stroke();
         c.strokeStyle = "#ff3030";
         c.lineWidth = 2.5;
         c.stroke();
         c.strokeStyle = "#fff8e8";
         c.lineWidth = 1;
         c.stroke();
     }
 }
 }
 }
}
