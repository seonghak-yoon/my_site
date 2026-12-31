"""김호빵 vs 박멍식 1대1 헤딩 축구 (Streamlit + HTML canvas)

실행:  streamlit run my_site/soccer_game.py   (사진 파일은 필요 없습니다)
"""
import streamlit as st
import streamlit.components.v1 as components

GAME_HTML = r"""
<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8">
<style>
*{box-sizing:border-box}
body{margin:0;background:#0b1630;font-family:'Arial Black','Malgun Gothic','Apple SD Gothic Neo',sans-serif;text-align:center}
canvas{display:block;margin:auto;width:100%;max-width:1050px;max-height:calc(100vh - 58px);
       object-fit:contain;outline:none;touch-action:none}
.bar{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;padding:10px}
button{border:2px solid #ffd447;background:#14284d;color:#fff;border-radius:8px;
       padding:7px 14px;font-weight:bold;cursor:pointer}
button:hover,button:focus-visible{background:#ffd447;color:#0b1630}
</style></head><body>
<canvas id="c" width="960" height="540" tabindex="0"></canvas>
<div class="bar">
  <button data-mode="easy">1인용 쉬움</button>
  <button data-mode="normal">1인용 보통</button>
  <button data-mode="hard">1인용 어려움</button>
  <button data-mode="two">2인용</button>
  <button id="pauseBtn">일시정지 (P)</button>
  <button id="soundBtn">소리 켜짐</button>
</div>
<script>
const cv = document.getElementById("c"), ctx = cv.getContext("2d");
const W=960, H=540, GY=465, GW=68, BAR=GY-170, TAU=Math.PI*2;
const rand=(a,b)=>a+Math.random()*(b-a);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

// ───────── 소리 ─────────
let audio=null, soundOn=true;
function beep(freq,dur=0.08,type="square",vol=0.06,slide=0){
  if(!soundOn||!audio) return;
  const o=audio.createOscillator(), g=audio.createGain(), t=audio.currentTime;
  o.type=type; o.frequency.setValueAtTime(freq,t);
  if(slide) o.frequency.exponentialRampToValueAtTime(Math.max(40,freq+slide),t+dur);
  g.gain.setValueAtTime(vol,t); g.gain.exponentialRampToValueAtTime(0.001,t+dur);
  o.connect(g).connect(audio.destination); o.start(t); o.stop(t+dur);
}
const whistle=()=>{beep(2100,.35,"square",.04,150)};
const cheer=()=>[523,659,784,1046].forEach((f,i)=>setTimeout(()=>beep(f,.18,"triangle",.1),i*110));

// ───────── 상태 ─────────
function makePlayer(id,side){
  return {id,side,name:id==="hoppang"?"김호빵":"박멍식",num:id==="hoppang"?"1":"2",
    x:0,y:GY,vx:0,vy:0,kick:0,cool:0,power:0,armed:0,stun:0,
    fx:{speed:0,big:0,frozen:0}};
}
const p1=makePlayer("hoppang",1), p2=makePlayer("meongsik",-1);
const ball={x:W/2,y:180,vx:0,vy:0,spin:0,shot:null,shotT:0,last:null,big:0,trail:[]};
let state="menu", mode="normal", score=[0,0], time=90, golden=false;
let wait=0, shake=0, banner="", parts=[], item=null, itemT=8, keys={}, pressed={};

function kickoff(dir=0){
  Object.assign(p1,{x:240,y:GY,vx:0,vy:0,kick:0,stun:0,armed:0});
  Object.assign(p2,{x:W-240,y:GY,vx:0,vy:0,kick:0,stun:0,armed:0});
  Object.assign(ball,{x:W/2,y:170,vx:dir*1.5,vy:0,shot:null,last:null,trail:[]});
  state="countdown"; wait=150; beep(440,.1);
}
function newMatch(m){
  mode=m; score=[0,0]; time=90; golden=false; item=null; itemT=8; parts=[]; ball.big=0;
  for(const p of [p1,p2]){p.power=0;p.fx={speed:0,big:0,frozen:0};}
  kickoff();
}

// ───────── 입력 (e.code 사용: 한글 입력 상태에서도 동작) ─────────
function unlock(){ if(!audio){const A=window.AudioContext||window.webkitAudioContext; if(A) audio=new A();} audio&&audio.resume(); }
addEventListener("keydown",e=>{
  if(/^(Arrow|Space|Enter|Numpad)/.test(e.code)) e.preventDefault();
  unlock();
  if(!keys[e.code]) pressed[e.code]=true;
  keys[e.code]=true;
  if(e.code==="KeyP"||e.code==="Escape") togglePause();
  if(state==="over"&&e.code==="Space") newMatch(mode);
});
addEventListener("keyup",e=>keys[e.code]=false);
addEventListener("blur",()=>{keys={}; if(state==="play") togglePause();});
cv.addEventListener("pointerdown",()=>{cv.focus();unlock();});
function togglePause(){
  if(state==="play") state="pause"; else if(state==="pause") state="play";
}
document.querySelectorAll("[data-mode]").forEach(b=>b.onclick=()=>{unlock();newMatch(b.dataset.mode);b.blur();cv.focus();});
pauseBtn.onclick=()=>{togglePause();pauseBtn.blur();cv.focus();};
soundBtn.onclick=()=>{soundOn=!soundOn;soundBtn.textContent=soundOn?"소리 켜짐":"소리 꺼짐";soundBtn.blur();cv.focus();};

// ───────── CPU ─────────
function cpuInput(){
  const lv={easy:{sp:.72,err:65,jump:.04,kick:.08},
            normal:{sp:.9,err:25,jump:.12,kick:.2},
            hard:{sp:1.05,err:5,jump:.3,kick:.5}}[mode];
  const p=p2, future=clamp(ball.x+ball.vx*14,40,W-40);
  let target=future+34+Math.sin(performance.now()/500)*lv.err;
  if(ball.x<W*0.3) target=W*0.55;            // 공이 멀면 수비 위치
  if(ball.x>p.x+12) target=W-95;             // 공이 뒤에 있으면 급히 복귀
  const dx=ball.x-p.x, near=Math.abs(dx)<100;
  return {
    left:target<p.x-10, right:target>p.x+10, speed:lv.sp,
    jump:near&&ball.y<p.y-110&&ball.y>p.y-250&&Math.random()<lv.jump,
    kick:dx<10&&dx>-90&&ball.y>p.y-80&&Math.random()<lv.kick,
    power:p.power>=100&&Math.abs(dx)<160
  };
}
const human=(L,R,J,K,S)=>({left:keys[L],right:keys[R],jump:keys[J],speed:1,
  kick:K.some(k=>pressed[k]),power:S.some(k=>pressed[k])});

// ───────── 선수 ─────────
const headR=p=>p.fx.big>0?52:40;
const headPos=p=>({x:p.x,y:p.y-46-headR(p)*0.82});
const footPos=p=>{
  const s=Math.sin(Math.PI*(1-p.kick/16));
  return p.kick>0?{x:p.x+p.side*(14+48*s),y:p.y-10-34*s}:{x:p.x+p.side*14,y:p.y-9};
};
function updatePlayer(p,c){
  for(const k in p.fx) if(p.fx[k]>0) p.fx[k]--;
  if(p.kick>0)p.kick--; if(p.cool>0)p.cool--; if(p.armed>0)p.armed--;
  p.power=Math.min(100,p.power+0.11);
  if(p.stun>0){p.stun--; p.vx*=0.9;}
  else if(p.fx.frozen>0){p.vx=0;}
  else{
    const sp=5.2*c.speed*(p.fx.speed>0?1.45:1);
    p.vx=c.left?-sp:c.right?sp:p.vx*0.6;
    if(c.jump&&p.y>=GY){p.vy=-13.2;beep(260,.08,"sine",.05,200);}
    if(c.kick&&p.cool<=0){p.kick=16;p.cool=24;beep(180,.06);}
    if(c.power&&p.power>=100){p.power=0;p.armed=240;beep(300,.4,"sawtooth",.07,900);}
  }
  p.vy+=0.66; p.y+=p.vy; p.x=clamp(p.x+p.vx,36,W-36);
  if(p.y>GY){p.y=GY;p.vy=0;}
}
function separate(){
  const d=p2.x-p1.x;
  if(Math.abs(d)<58&&Math.abs(p1.y-p2.y)<90){
    const push=(58-Math.abs(d))/2*(d>=0?1:-1);
    p1.x=clamp(p1.x-push,36,W-36); p2.x=clamp(p2.x+push,36,W-36);
  }
}

// ───────── 공 물리 ─────────
const ballR=()=>ball.big>0?30:18;
function burst(x,y,color,n=10){
  for(let i=0;i<n;i++) parts.push({x,y,vx:rand(-5,5),vy:rand(-7,2),life:rand(20,50),color});
}
function bounce(cx,cy,cr,pvx,pvy,power){
  const dx=ball.x-cx, dy=ball.y-cy, d=Math.hypot(dx,dy)||0.01, min=ballR()+cr;
  if(d>=min) return false;
  const nx=dx/d, ny=dy/d;
  ball.x=cx+nx*min; ball.y=cy+ny*min;
  const rel=(ball.vx-pvx)*nx+(ball.vy-pvy)*ny;
  if(rel<0){ball.vx-=(1+power)*rel*nx; ball.vy-=(1+power)*rel*ny;}
  return true;
}
function fire(p){
  p.armed=0; ball.shot=p.id; ball.shotT=80;
  ball.vx=p.side*(p.id==="hoppang"?17:13.5);
  ball.vy=p.id==="hoppang"?-2.5:-9;           // 호빵: 직선 불꽃슛 / 멍식: 감아차기
  shake=14; burst(ball.x,ball.y,p.id==="hoppang"?"#ff5a1f":"#4de8ff",24);
  beep(120,.3,"sawtooth",.12,600);
}
function touch(p,part){
  if(ball.shot&&ball.shot!==p.id){           // 상대 필살슛을 맞으면 기절
    p.stun=55; p.vx=-p.side*9; p.vy=-6; ball.shot=null;
    ball.vx*=-0.35; ball.vy=-7; shake=16; beep(90,.3,"sawtooth",.12);
    return;
  }
  ball.last=p;
  p.power=Math.min(100,p.power+2);
  if(p.armed>0) return fire(p);
  if(part==="kick"){ball.vx=p.side*12+p.vx*0.4; ball.vy=-7.5; burst(ball.x,ball.y,"#fff",7); beep(150,.09,"square",.1,-80);}
  else beep(330,.04,"sine",.07);
}
function updateBall(){
  if(ball.big>0)ball.big--;
  if(ball.shot&&--ball.shotT<=0) ball.shot=null;
  const r=ballR(), STEP=4;
  ball.vy+=ball.shot==="hoppang"?0.1:0.42;
  ball.vx*=0.997;
  for(let i=0;i<STEP;i++){
    ball.x+=ball.vx/STEP; ball.y+=ball.vy/STEP;
    for(const p of [p1,p2]){
      const h=headPos(p), f=footPos(p);
      if(p.kick>3&&p.kick<14&&Math.hypot(ball.x-f.x,ball.y-f.y)<r+17){
        bounce(f.x,f.y,17,p.vx,p.vy,0.8); p.kick=3; touch(p,"kick");
      }
      if(bounce(h.x,h.y,headR(p),p.vx,p.vy,0.82)) touch(p,"head");
      if(bounce(p.x,p.y-30,22,p.vx,p.vy,0.6)) touch(p,"body");
    }
    // 크로스바 (선분 충돌)
    for(const [a,b] of [[0,GW],[W-GW,W]]){
      if(bounce(clamp(ball.x,a,b),BAR,6,0,0,0.75)){
        if(Math.abs(ball.vx)<2) ball.vx+=a===0?0.5:-0.5;   // 바 위에 멈춤 방지
        if(Math.hypot(ball.vx,ball.vy)>4) beep(900,.12,"triangle",.1);
      }
    }
    if(ball.y>GY-r){ball.y=GY-r; if(ball.vy>2)beep(110,.04,"sine",.05); ball.vy=ball.vy>1.5?-ball.vy*0.74:0; ball.vx*=0.995;}
    if(ball.y<r){ball.y=r; ball.vy=Math.abs(ball.vy)*0.7;}
    if(ball.x<r){ball.x=r; ball.vx=Math.abs(ball.vx)*0.7;}
    if(ball.x>W-r){ball.x=W-r; ball.vx=-Math.abs(ball.vx)*0.7;}
  }
  const max=ball.shot?18:14;
  ball.vx=clamp(ball.vx,-max,max); ball.vy=clamp(ball.vy,-max,max);
  ball.spin+=ball.vx/r;
  ball.trail.push([ball.x,ball.y]); if(ball.trail.length>12) ball.trail.shift();

  if(ball.y>BAR+6){
    if(ball.x<GW-r*0.6) goal(1); else if(ball.x>W-GW+r*0.6) goal(0);
  }
}
function goal(i){
  if(state!=="play") return;
  score[i]++; const p=i?p2:p1;
  banner=p.name+" GOAL!"; state="goal"; wait=150; shake=22; cheer();
  for(let k=0;k<5;k++) burst(rand(200,760),rand(100,300),["#ffd447","#54b5ff","#ff5c7a","#6dff9c"][k%4],22);
}
function endMatch(){ state="over"; whistle(); setTimeout(whistle,400); }

// ───────── 아이템 ─────────
const ITEMS={speed:["⚡","#ffd447","SPEED UP"],big:["🗿","#6dff9c","BIG HEAD"],
             frozen:["❄","#8fdcff","FREEZE"],ball:["⚽","#ff8ad0","BIG BALL"]};
let notice="", noticeT=0;
function updateItem(){
  if(noticeT>0)noticeT--;
  if(!item){
    if(--itemT<=0){
      const keysI=Object.keys(ITEMS);
      item={type:keysI[rand(0,keysI.length)|0],x:rand(250,710),y:rand(150,270),life:420}; itemT=480;
    }
    return;
  }
  if(--item.life<=0){item=null;return;}
  const p=ball.last;
  if(p&&Math.hypot(ball.x-item.x,ball.y-item.y)<ballR()+26){
    const other=p===p1?p2:p1;
    if(item.type==="speed") p.fx.speed=420;
    if(item.type==="big") p.fx.big=420;
    if(item.type==="frozen") other.fx.frozen=120;
    if(item.type==="ball") ball.big=420;
    notice=p.name+" · "+ITEMS[item.type][2]; noticeT=90;
    burst(item.x,item.y,ITEMS[item.type][1],20); beep(600,.25,"triangle",.1,800);
    item=null;
  }
}

// ───────── 업데이트 (초당 60회 고정) ─────────
let tick=0;
function update(){
  if(state==="menu"||state==="pause"||state==="over") return;
  for(const q of parts){q.x+=q.vx;q.y+=q.vy;q.vy+=0.25;q.life--;}
  parts=parts.filter(q=>q.life>0); shake*=0.88;
  if(state==="countdown"){
    if(--wait<=0){state="play";whistle();} else if(wait%50===0) beep(440,.1);
    return;
  }
  if(state==="goal"){
    if(--wait<=0){
      if(golden||time<=0&&score[0]!==score[1]) endMatch();
      else kickoff(score[0]>score[1]?1:-1);
    }
    return;
  }
  updatePlayer(p1,human("KeyA","KeyD","KeyW",["KeyS","Space"],["KeyE","ShiftLeft"]));
  updatePlayer(p2,mode==="two"
    ?human("ArrowLeft","ArrowRight","ArrowUp",["ArrowDown"],["Enter","NumpadEnter","ShiftRight"])
    :cpuInput());
  separate(); updateBall(); updateItem();
  if(state==="play"&&!golden&&++tick>=60){
    tick=0; time--;
    if(time<=0){
      if(score[0]===score[1]){golden=true;kickoff();} else endMatch();
    }
  }
}

// ───────── 그리기 ─────────
function circle(x,y,r,fill,stroke,lw=3){
  ctx.beginPath();ctx.arc(x,y,r,0,TAU);
  if(fill){ctx.fillStyle=fill;ctx.fill();}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke();}
}
function box(x,y,w,h,r,fill){ctx.fillStyle=fill;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill();}
function text(t,x,y,size,color="#fff",align="center"){
  ctx.font=`900 ${size}px 'Arial Black','Malgun Gothic','Apple SD Gothic Neo',sans-serif`; ctx.textAlign=align; ctx.textBaseline="middle";
  ctx.lineWidth=size/6; ctx.strokeStyle="#0b1630"; ctx.lineJoin="round";
  ctx.strokeText(t,x,y); ctx.fillStyle=color; ctx.fillText(t,x,y);
}
function stadium(){
  const g=ctx.createLinearGradient(0,0,0,GY);
  g.addColorStop(0,"#071235"); g.addColorStop(1,"#345b9c");
  ctx.fillStyle=g; ctx.fillRect(-30,-30,W+60,H+60);
  for(const x of [70,890]){                       // 조명탑
    ctx.fillStyle="#22365f"; ctx.fillRect(x-4,75,8,170);
    circle(x,70,65,"rgba(255,250,200,.12)");
    for(let i=0;i<8;i++) circle(x-24+(i%4)*16,62+(i>3?15:0),6,"#fff7c2");
  }
  box(-10,180,W+20,200,0,"#1b294b");
  const cheering=state==="goal", t=performance.now();
  for(let row=0;row<7;row++) for(let i=0;i<50;i++){ // 관중
    const x=i*20+(row%2)*10, y=198+row*24+(cheering?Math.sin(t/80+i+row)*5:Math.sin(t/600+i*3+row)*1.2);
    const c=["#d94f5c","#e8e8f0","#3f8ee0","#f2c14e","#5bbf8a"][(i*7+row*3)%5];
    box(x-7,y+4,14,13,4,c); circle(x,y,5.5,["#f1c9a5","#c98e67","#8d5a3c"][(i+row)%3]);
  }
  box(0,370,W,28,0,"#0d1530");                     // 광고판
  ["동네 결승전","호빵  vs  멍식","GOAL!"].forEach((s,i)=>text(s,160+i*320,385,15,"#ffd447"));
  for(let i=0;i<12;i++){ctx.fillStyle=i%2?"#2f9e4f":"#36ad59";ctx.fillRect(i*80,398,80,H-398+30);}
  ctx.strokeStyle="rgba(255,255,255,.75)";ctx.lineWidth=3;ctx.beginPath();
  ctx.moveTo(0,GY);ctx.lineTo(W,GY);ctx.moveTo(W/2,398);ctx.lineTo(W/2,H);ctx.stroke();
  ctx.beginPath();ctx.ellipse(W/2,GY,90,32,0,0,TAU);ctx.stroke();
}
function goals(){
  for(const [x,d] of [[0,1],[W,-1]]){
    ctx.strokeStyle="rgba(255,255,255,.4)";ctx.lineWidth=1;ctx.beginPath();
    for(let i=0;i<=GW;i+=11){ctx.moveTo(x+d*i,BAR);ctx.lineTo(x+d*i,GY);}
    for(let y=BAR;y<=GY;y+=14){ctx.moveTo(x,y);ctx.lineTo(x+d*GW,y);}
    ctx.stroke();
    box(Math.min(x,x+d*GW),BAR-6,GW,12,5,"#fff");
    circle(x+d*GW,BAR,7,"#fff","#c5ccd8",2);
  }
}
function ellipse(x,y,rx,ry,fill,rot=0){
  ctx.beginPath();ctx.ellipse(x,y,rx,ry,rot,0,TAU);ctx.fillStyle=fill;ctx.fill();
  ctx.strokeStyle="#3a2418";ctx.lineWidth=3;ctx.stroke();
}
function face(p,r){
  const hurt=p.stun>0;
  for(const x of [-r*.32,r*.32]){
    if(hurt) text("×",x,-r*.08,r*.4,"#fff");
    else{circle(x,-r*.08,r*.13,"#2a1a12");circle(x+p.side*2,-r*.13,r*.045,"#fff");}
  }
  for(const x of [-r*.58,r*.58]) circle(x,r*.2,r*.14,"rgba(255,110,130,.55)");
}
function hoppangHead(p,r){                       // 김호빵: 김 나는 호빵
  const t=performance.now()/300;
  ctx.strokeStyle="rgba(255,255,255,.7)";ctx.lineWidth=4;ctx.lineCap="round";
  for(const i of [-1,0,1]){
    ctx.beginPath();
    for(let k=0;k<5;k++) ctx.lineTo(i*r*.4+Math.sin(t+k+i)*4,-r-4-k*5);
    ctx.stroke();
  }
  ellipse(0,0,r*1.06,r,"#fff4dc");
  ellipse(0,r*.72,r*.7,r*.2,"#efd9a8");
  ctx.strokeStyle="#d7b77a";ctx.lineWidth=3;
  for(const x of [-10,0,10]){ctx.beginPath();ctx.moveTo(0,-r*.94);ctx.quadraticCurveTo(x,-r*.75,x*1.6,-r*.58);ctx.stroke();}
  face(p,r);
  ctx.strokeStyle="#7a3b24";ctx.lineWidth=3;ctx.beginPath();ctx.arc(0,r*.18,r*.2,.15,Math.PI-.15);ctx.stroke();
}
function meongsikHead(p,r){                      // 박멍식: 강아지
  const flap=clamp(p.vy*.03,-.5,.3);
  ellipse(0,0,r,r*.98,"#e0a45c");
  for(const s of [-1,1]) ellipse(s*r*.9,-r*.15,r*.28,r*.6,"#8a5528",-s*(.35-flap));
  ellipse(0,r*.34,r*.56,r*.42,"#fff1dc");
  face(p,r);
  ellipse(0,r*.14,r*.17,r*.12,"#2a1a12");
  ellipse(p.side*r*.08,r*.58,r*.13,r*.16,"#ff7b8c");
  ctx.strokeStyle="#3a2418";ctx.beginPath();ctx.arc(-r*.13,r*.35,r*.13,0,Math.PI);ctx.arc(r*.13,r*.35,r*.13,Math.PI,0,true);ctx.stroke();
}
function drawHead(p){
  const h=headPos(p), r=headR(p);
  ctx.save(); ctx.translate(h.x,h.y); ctx.rotate(p.stun>0?Math.sin(p.stun/3)*0.3:p.vx*0.018);
  (p.id==="hoppang"?hoppangHead:meongsikHead)(p,r);
  ctx.restore();
}
function drawBoot(x,y,side,angle){
  ctx.save();ctx.translate(x,y);ctx.scale(side,1);ctx.rotate(angle);
  box(-15,-8,34,16,8,"#f4f6fa"); box(-6,-8,6,16,0,"#ff3d5a");
  for(const i of [-10,2,12]) box(i,8,4,4,1,"#222");
  ctx.restore();
}
function drawPlayer(p){
  const R=p.id==="hoppang", air=GY-p.y;
  ctx.fillStyle="rgba(0,0,0,.25)";ctx.beginPath();ctx.ellipse(p.x,GY+4,38-air/10,7,0,0,TAU);ctx.fill();
  if(p.armed>0) for(let i=0;i<14;i++)
    circle(p.x+rand(-42,42),p.y-rand(0,120),rand(3,9),R?"rgba(255,100,20,.55)":"rgba(60,220,255,.55)");
  const walk=p.y>=GY&&Math.abs(p.vx)>1?Math.sin(performance.now()/60)*8:0;
  drawBoot(p.x-p.side*14+walk,p.y-9,p.side,0);
  // 유니폼: 호빵은 주황, 멍식은 보라
  box(p.x-24,p.y-58,48,40,11,R?"#f26a2e":"#7b4fd1");
  if(R) box(p.x-24,p.y-58,13,40,6,"#8c2f12");
  else for(const i of [-18,-4,10]) box(p.x+i,p.y-58,8,40,0,"#c6a2ff");
  box(p.x-24,p.y-24,48,10,4,R?"#8c2f12":"#111a33");
  text(p.num,p.x,p.y-38,17,"#fff");
  for(const s of [-1,1]) circle(p.x+s*28,p.y-40+s*walk*.4,8,R?"#fff4dc":"#e0a45c","#3a2418",2);
  const f=footPos(p);
  drawBoot(f.x-walk*(p.kick?0:1),f.y,p.side,p.kick?-Math.sin(Math.PI*p.kick/16)*0.9:0);
  drawHead(p);
  if(p.fx.frozen>0) box(p.x-48,p.y-135,96,138,14,"rgba(150,225,255,.45)");
  if(p.stun>0) for(let i=0;i<3;i++){const a=performance.now()/150+i*TAU/3;text("★",p.x+Math.cos(a)*34,p.y-135+Math.sin(a)*9,20,"#ffd447");}
}
function drawBall(){
  const r=ballR();
  ctx.fillStyle="rgba(0,0,0,.25)";ctx.beginPath();ctx.ellipse(ball.x,GY+4,r,5,0,0,TAU);ctx.fill();
  if(ball.shot) ball.trail.forEach(([x,y],i)=>
    circle(x,y,r*(i+3)/14,ball.shot==="hoppang"?`rgba(255,${60+i*14},0,.55)`:`rgba(40,${150+i*8},255,.55)`));
  ctx.save();ctx.translate(ball.x,ball.y);ctx.rotate(ball.spin);
  circle(0,0,r,"#fff","#111a33",2);
  ctx.beginPath();ctx.arc(0,0,r,0,TAU);ctx.clip();
  ctx.fillStyle="#111a33";ctx.beginPath();
  for(let i=0;i<5;i++){const a=i*TAU/5;ctx.lineTo(Math.cos(a)*r*.38,Math.sin(a)*r*.38);}
  ctx.fill();
  for(let i=0;i<5;i++){const a=i*TAU/5+.62;circle(Math.cos(a)*r,Math.sin(a)*r,r*.27,"#111a33");}
  ctx.restore();
}
function hud(){
  box(240,10,480,62,14,"rgba(8,16,40,.9)");
  text("김호빵",330,41,22,"#ff9a5c"); text("박멍식",632,41,22,"#c6a2ff");
  text(`${score[0]} : ${score[1]}`,480,32,32);
  text(golden?"GOLDEN GOAL":`${time}초`,480,59,14,"#ffd447");
  for(const [p,x] of [[p1,20],[p2,W-220]]){
    box(x,18,200,18,9,"#0b1630");
    if(p.power>2) box(x+3,21,194*p.power/100,12,6,p.power>=100?(performance.now()%300<150?"#fff":"#ffd447"):"#ff9638");
    const key=p===p1?"E":mode==="two"?"ENTER":"CPU";
    text(p.power>=100?`필살슛 준비! [${key}]`:p.armed>0?"공에 닿으면 발사!":"파워 게이지",x+100,52,13);
  }
}
function overlay(title,lines){
  ctx.fillStyle="rgba(5,10,30,.72)";ctx.fillRect(0,0,W,H);
  text(title,W/2,165,46,"#ffd447");
  lines.forEach((l,i)=>text(l,W/2,240+i*40,19));
}
function draw(){
  ctx.save();
  if(shake>0.5) ctx.translate(rand(-shake,shake)*.5,rand(-shake,shake)*.5);
  stadium(); goals();
  if(item){
    const [icon,color]=ITEMS[item.type], bob=Math.sin(performance.now()/200)*4;
    if(item.life>90||item.life%20<12){circle(item.x,item.y+bob,26,color,"#fff",4);text(icon,item.x,item.y+bob,24);}
  }
  drawPlayer(p1); drawPlayer(p2); drawBall();
  for(const q of parts) box(q.x,q.y,6,6,1,q.color);
  ctx.restore();
  hud();
  if(noticeT>0) text(notice,W/2,110,24,"#6dff9c");
  if(state==="countdown"){ if(golden) text("먼저 넣으면 승리!",W/2,130,28,"#ffd447"); text(Math.ceil(wait/50),W/2,230,90); }
  if(state==="goal") text(banner,W/2,200+Math.sin(performance.now()/90)*6,66,"#ffd447");
  if(state==="menu") overlay("김호빵 vs 박멍식",["아래 버튼에서 모드를 선택하세요",
    "김호빵: A·D 이동 / W 점프 / S·Space 킥 / E 필살슛",
    "박멍식(2인용): ← → 이동 / ↑ 점프 / ↓ 킥 / Enter 필살슛",
    "공으로 아이템을 맞히면 효과 발동!"]);
  if(state==="pause") overlay("일시정지",["P 키를 누르면 계속합니다"]);
  if(state==="over") overlay(score[0]>score[1]?"김호빵 승리!":"박멍식 승리!",
    [`${score[0]} : ${score[1]}`,"Space 키로 다시 하기"]);
}

// ───────── 루프 ─────────
let last=performance.now(), acc=0;
function loop(now){
  acc+=Math.min(now-last,100); last=now;
  while(acc>=1000/60){update(); pressed={}; acc-=1000/60;}
  draw(); requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
</script></body></html>
"""

st.set_page_config(page_title="김호빵 vs 박멍식", page_icon="⚽", layout="wide")
st.markdown(
    "<style>.stApp{background:#0b1630}"
    ".block-container{max-width:1100px;padding:2.5rem 1rem 0}</style>",
    unsafe_allow_html=True,
)

if hasattr(st, "iframe"):      # 최신 Streamlit
    st.iframe(GAME_HTML, height=660)
else:                          # 이전 버전
    components.html(GAME_HTML, height=660, scrolling=False)