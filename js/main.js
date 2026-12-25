// The page: loading, controls, panels, quality that follows the frame rate, and the frame loop.
'use strict';
{const L=window.LV,$=i=>document.getElementById(i),T=(e,s)=>{if(e.textContent!==s)e.textContent=s;};const cl=(x,a,b)=>x<a?a:x>b?b:x;
const KEY='lake-valley-1';let saved={};try{saved=JSON.parse(localStorage.getItem(KEY))||{};}catch{}
const fine=window.matchMedia&&matchMedia('(pointer:fine)').matches,calm=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches);
// chooses among eight steps (four levels, each at two sizes) from measured frame times
L.Tuner=class{constructor(s=2){this.s=s;this.n=8;this.a=[];this.wait=1.5;this.good=0;this.cap=7;this.capT=0;this.up=0;}
  get level(){return this.s>>1;} get size(){return this.s&1?1:.84;}
  // gpu: measured milliseconds of drawing, 0 where the browser will not say. Leaves the phone about half of its time to rest
  push(dt,gpu=0){if(dt>.4)return 0;this.wait-=dt;this.capT-=dt;if(this.capT<0)this.cap=gpu>0?7:4;if(this.wait>0){this.a.length=0;return 0;}this.a.push(dt);if(this.a.length<45)return 0;const m=this.a.sort((x,y)=>x-y)[22];this.a=[];this.up+=1;
    if((m>.0285||gpu>13.5)&&this.s>0){const d=m>.055||gpu>34?3:m>.040||gpu>22?2:1;this.cap=Math.max(0,this.s-1);this.capT=this.up<12?90:40;this.s=Math.max(0,this.s-d);this.wait=.8;this.good=0;return -1;}
    if(m<.0186&&(gpu?gpu<7.5:1)&&this.s<this.cap){if(++this.good>=4){this.s++;this.good=0;this.wait=.8;this.up=0;return 1;}}else this.good=0;return 0;}};
const S={q:-1,rt:true,bob:!calm,music:true,sens:1,sound:true,...saved.s};
const HOST=window.LakeApp||null,LIGHT=/[?&]light=/.test(location.search); // inside the phone app; restarted after running out of memory
let R,W,V,P,A,we,tune=new L.Tuner(LIGHT?0:2),canvas=$('view'),gl,E={},last=0,started=false,ui=true,running=false,lost=false,fadeT=null,fps=60,placeT={},cw=0,ch=0,sheet=null;L.now=0;
const step=t=>new Promise(r=>requestAnimationFrame(()=>setTimeout(r,0)));
const say=(m,p)=>{T($('msg'),m);if(p!==undefined){$('load').firstElementChild.style.width=(p*100).toFixed(1)+'%';$('load').setAttribute('aria-valuenow',Math.round(p*100));}};
const oops=(t,again)=>{running=false;$('cover').classList.remove('gone','live');$('hud').classList.add('off');T($('lead'),t);$('load').hidden=true;T($('msg'),'');const b=$('go');b.hidden=!again;T(b,'重新打开');b.onclick=()=>location.reload();};
const save=()=>{if(!P||!started)return;const st=P.seat?P.seat.at:P.afloat?[P.shore[0],0,P.shore[1]]:[P.x,0,P.z];try{localStorage.setItem(KEY,JSON.stringify({s:S,x:+st[0].toFixed(2),z:+st[2].toFixed(2),yaw:+P.yaw.toFixed(3),pitch:+P.pitch.toFixed(3),w:we.kind,auto:we.auto,ss:we.season,h:+we.hour.toFixed(3),flow:we.flow}));}catch{}};

async function boot(){
  if(L.Native&&HOST&&HOST.vkOpen){let why='x';try{why=HOST.vkOpen();}catch(e){console.error(e);}if(!why)return nativeBoot();}
  try{gl=canvas.getContext('webgl2',{antialias:false,alpha:false,depth:false,stencil:false,powerPreference:'high-performance',preserveDrawingBuffer:false});}catch{}
  if(!gl)return oops(HOST?'手机里的 Android System WebView 版本太旧，画不出三维画面。在应用商店更新它，再打开试试。':'这个浏览器打不开三维画面（需要 WebGL 2）。换新一点的 Chrome、Edge 或 Safari 再打开试试。');
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;save();oops('显卡暂时收回了画面。重新打开就能回到刚才的位置。',true);});
  R=new L.GL(gl);if(!R.cbh)return oops('这台设备的显卡不支持画这种光影，没法打开山谷。');
  if(typeof DecompressionStream==='undefined')return oops(HOST?'手机里的 Android System WebView 版本太旧，解不开场景数据。在应用商店更新它，再打开试试。':'这个浏览器版本太旧，解不开场景数据。更新浏览器后再打开试试。');
  W=new L.World(R);V=new L.Render(R,W);await step(); // shaders start compiling while data arrives
  await W.load('data/',p=>say('正在把山谷搬过来',p*.72));
  const parts=[['铺开山谷的地面','terrain'],['放水进溪流','brook'],['贴上草叶和树皮','sheets'],['种树、搭木屋','models'],['一片片长出叶子','twigs'],['算好每棵树怎么挡光','volumes'],['把东西放到位','place'],['理清光线要走的路','grid']];
  let k=0;for(const [m,f] of parts){say(m,.72+.16*k++/parts.length);await step();W[f]();}
  say('准备光线追踪',.89);await step();const t0=performance.now();for(let r=0;r<1&&performance.now()-t0<60000;){r=V.ready();say('准备光线追踪',.89+.08*r);if(r<1)await new Promise(q=>setTimeout(q,40));}
  await step();V.init();await enter();
}
// everything after the renderer is ready
async function enter(){W.bin.terrain=null;P=new L.Player(W);P.calm=!S.bob;A=new L.Audio(W);we=new L.Weather({weather:saved.w,season:saved.ss,hour:saved.h});if(saved.auto===false)we.auto=false;if(saved.flow===0)we.flow=0;we.settle();
  if(Number.isFinite(saved.x)&&Number.isFinite(saved.z)){P.to(saved.x,saved.z);P.yaw=saved.yaw||0;P.pitch=saved.pitch||0;}else P.to(84.5,37,-56,3);
  Object.assign(L,{app:{get P(){return P},get we(){return we},get V(){return V},get A(){return A},get E(){return E},get W(){return W},tune,S,go:travel,get gl(){return gl}}});
  buildUI();size(true);say('点亮第一缕阳光',.98);await step();E.all=true;frame(0);E.all=false;say('',1);await step();
  running=true;last=performance.now();requestAnimationFrame(tick);$('cover').classList.add('live');$('load').hidden=true;T($('msg'),fine?'WASD 走路，拖动鼠标看四周':'左手拇指走路，右手拇指看四周');const b=$('go');b.hidden=false;b.onclick=begin;
}
// inside the phone app the valley is drawn by the app itself, underneath this page: here it only keeps the world going and sends each frame's numbers
let VK=null;const b64=u=>{let t='';for(let i=0;i<u.length;i+=24573)t+=btoa(String.fromCharCode.apply(null,u.subarray(i,i+24573)));return t;};
async function nativeBoot(){document.documentElement.classList.add('native');VK={name:''};HOST.vkLoad();const R0={cpu:true};W=new L.World(R0);await W.load('data/',p=>say('正在把山谷搬过来',p*.3),['terrain','water','place','sounds']);
  for(const [m,f] of [['铺开山谷的地面','terrain'],['放水进溪流','brook'],['把东西放到位','place']]){say(m);await step();W[f]();}
  for(;;){const [s,p]=HOST.vkState().split('|').map(Number);if(s===2)break;if(s!==1){HOST.vkFail();location.reload();return;}say(p<.45?'种树、搭木屋':p<.75?'贴上草叶和树皮':'准备光线追踪',.3+.67*p);await new Promise(q=>setTimeout(q,60));}
  VK.name=HOST.vkName();V=new L.Native(W,{size:(w,h,l)=>HOST.vkSize(w,h,!!shot,l.join(',')),frame:o=>{const ms=HOST.vkFrame(b64(new Uint8Array(o.buffer)));if(ms<0){HOST.vkFail();throw Error('native');}V.gpuMs=ms;}});await enter();
}
// the phone's back button: close what is open, else say that nothing was
L.back=()=>{if(!$('photo').hidden){$('photoX').onclick();return true;}if(sheet){open(null);return true;}if(started&&!ui){show(true);return true;}if(P&&P.auto){P.stroll(false);slowUI();return true;}return false;};
function begin(){if(started)return;started=true;$('cover').classList.add('gone');setTimeout(()=>{$('cover').hidden=true;},900);$('hud').classList.remove('off');if(S.sound)A.start();if(!fine)hint('左边滑动走路，右边滑动看四周',9);canvas.focus&&canvas.focus({preventScroll:true});}
// ---- size and quality
function level(){return S.q<0?{...L.LEVELS[tune.level],m:tune.size}:{...L.LEVELS[S.q],m:1};}
function size(force){const w=window.innerWidth||1,h=window.innerHeight||1;if(!force&&w===cw&&h===ch)return;cw=w;ch=h;const q=level();const r=Math.min(window.devicePixelRatio||1,Math.sqrt(q.op*1e6/(w*h)))*Math.sqrt(q.m);let ow=Math.max(64,Math.round(w*r)),oh=Math.max(64,Math.round(h*r));if(!VK){if(canvas.width!==ow)canvas.width=ow;if(canvas.height!==oh)canvas.height=oh;}else{ow&=~1;oh&=~1;}q.mp*=q.m;V.resize(ow,oh,q);
  const asp=w/h;E.fov=cl(2*Math.atan(Math.tan(24*Math.PI/180)/asp),50*Math.PI/180,74*Math.PI/180);showQ();}
// ---- photographs: the world holds still while sixteen frames settle into one large, clean picture
let shot=null;const canSave=()=>{try{return !!HOST&&HOST.canSave();}catch{return false;}};
function shoot(){if(shot||!running||!started)return;const w=cw,h=ch,k=Math.sqrt(Math.min(3.3e6,w*h*Math.pow(Math.max(2,window.devicePixelRatio||1),2))/(w*h)),q={...L.LEVELS[3],op:9,mp:9,scale:1,sh:16,sr:130};shot={n:0,N:16,rt:E.rt};mv.stick=mv.look=null;mv.vx=mv.vy=0;A.click&&A.click();$('fade').classList.add('flash','on');const pw=Math.round(w*k),ph=Math.round(h*k);if(!VK){canvas.width=pw;canvas.height=ph;}V.resize(pw,ph,q);}
function develop(){const s=shot;frame(0);if(++s.n<s.N)return;const done=b=>{shot=null;size(true);$('fade').classList.remove('on');setTimeout(()=>$('fade').classList.remove('flash'),400);if(b)picture(b);};if(VK){let r='';try{r=HOST.vkPhoto();}catch(e){console.error(e);}if(r.length<9)return done(null);VK.saved=r[0]==='1';const t=atob(r.slice(1)),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return done(new Blob([u],{type:'image/jpeg'}));}try{canvas.toBlob(done,'image/jpeg',.93);}catch{done(null);}}
let photoB=null,photoU='';async function picture(b){photoB=b;if(photoU)URL.revokeObjectURL(photoU);$('photoI').src=photoU=URL.createObjectURL(b);$('photo').hidden=false;$('photoS').hidden=!!HOST;T($('photoT'),HOST?'':fine?'':'长按照片也可以保存');if(HOST){let ok=false;if(VK)ok=VK.saved;else if(canSave()){const t=b64(new Uint8Array(await b.arrayBuffer()));try{ok=HOST.savePhoto(t);}catch{}}T($('photoT'),ok?'已经存进相册「湖边山谷」':'没能存进相册');}}
async function keep(){const n='湖边山谷-'+clock(we.hour).replace(':','')+'.jpg';try{const f=new File([photoB],n,{type:'image/jpeg'});if(!fine&&navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f]});return;}}catch(e){if(e&&e.name==='AbortError')return;}const a=document.createElement('a');a.href=photoU;a.download=n;a.click();}
function showQ(){const l=level(),s=S.q<0?'自动，现在是'+l.k:l.k;T($('oQ'),`${s} · ${V.w}×${V.h} · 每秒 ${Math.round(fps)} 帧`);if(HOST&&HOST.vkMode)T($('oE'),VK?(VK.name[0]==='1'?'硬件光线追踪':'光线追踪由着色器计算')+' · '+VK.name.slice(1):'没有用 Vulkan');}
// ---- frame
const mv={k:{},stick:null,look:null,vx:0,vy:0};
function frame(dt){L.now+=dt;we.step(dt);for(const e of we.events)A.event(e);we.events.length=0;we.env(E);E.time=L.now;E.dt=dt;E.rt=S.rt;
  const k=mv.k,kx=(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0),ky=(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0);let ix=kx,iy=ky,run=!!(k.ShiftLeft||k.ShiftRight);if(kx&&ky){ix*=.707;iy*=.707;}if(mv.stick){ix=mv.stick.x;iy=mv.stick.y;run=mv.stick.run;}P.in.x=started?ix:0;P.in.y=started?iy:0;P.in.run=run||running&&$('bRun').getAttribute('aria-pressed')==='true';
  if(!mv.look&&(mv.vx||mv.vy)){P.look(mv.vx*dt,mv.vy*dt);const f=Math.exp(-dt*6);mv.vx*=f;mv.vy*=f;if(Math.hypot(mv.vx,mv.vy)<.01)mv.vx=mv.vy=0;}
  P.step(dt);for(const s of P.steps){const sn=E.wet[1]>.45&&!/wood|stone|water/.test(s.s);A.step(sn?'snow':s.s,s.v);}P.steps.length=0;if(P.rings){for(const r of P.rings)V.ripple(r[0],r[1],r[2],E.time);P.rings.length=0;}E.boat=P.boat;P.camera(E);V.lightsFor(E);V.frame(E);for(const e of V.events)A.plop&&A.plop(...V.earOf(E,e));V.events.length=0;
  const f=W.man.floors;const inn=Math.abs(P.x-f[0].x)<f[0].hl&&Math.abs(P.z-f[0].z)<f[0].hw&&P.gy>f[0].y-.3;const rf=V.roofFor(E.cam),roof=Math.abs(P.x-rf[0])<rf[2]&&Math.abs(P.z-rf[1])<rf[3];A.update(E,we,Math.max(dt,.001),{inside:inn,roof,music:S.music});}
let slowT=0,due=0;function tick(now){if(lost)return;requestAnimationFrame(tick);if(!running||document.hidden||!$('photo').hidden){last=now;return;}
  // never more than 60 pictures a second, 30 when saving power: a fast screen would only make the phone hot
  {const gap=1000/(level().k==='省电'?30:60);if(now<due-1.5)return;due=Math.max(due+gap,now+gap*.35);}if(shot){last=now;try{develop();}catch(e){console.error(e);shot=null;size(true);$('fade').classList.remove('on','flash');}return;}const raw=(now-last)/1000;last=now;if(raw<=0)return;fps+=(1/Math.max(raw,.004)-fps)*.05;size();const dt=Math.min(raw,.066);
  if(S.q<0&&tune.push(raw,V.gpuMs||0)){size(true);V.gpuMs=0;}
  try{frame(dt);}catch(e){console.error(e);return oops('画面出了点问题，没能继续。重新打开就能回到刚才的位置。',true);}
  if((slowT+=raw)>.3){slowT=0;slowUI();}}
// ---- things that change now and then
const clock=h=>{const m=Math.floor(h*60+.001)%1440;return String(m/60|0).padStart(2,'0')+':'+String(m%60).padStart(2,'0');};
let hintT=0,saveT=0;function hint(t,s=5){T($('hint'),t);$('hint').classList.add('on');clearTimeout(hintT);hintT=setTimeout(()=>$('hint').classList.remove('on'),s*1000);}
function press(id,v){const e=typeof id==='string'?$(id):id,s=String(!!v);if(e.getAttribute('aria-pressed')!==s)e.setAttribute('aria-pressed',s);}
function slowUI(){const w=L.WEATHER[we.kind];T($('chipW'),w.n);T($('chipT'),clock(we.hour));const u=$('chip').querySelector('use');if(u.getAttribute('href')!=='#i-'+we.kind)u.setAttribute('href','#i-'+we.kind);
  for(const b of $('wx').children)press(b,b.dataset.k===we.kind);for(const b of $('ss').children)press(b,b.dataset.k===we.season);$('cAuto').checked=we.auto;$('cFlow').checked=!!we.flow;T($('oT'),clock(we.hour));if(!mv.slide)$('rT').value=we.hour;press('bStroll',P.auto);
  const s=P.seat,bo=P.afloat?P.sitT>1.4&&P.landing():P.nearBoat(),n=s||P.afloat||bo?null:P.near();$('bSit').hidden=!(s?P.sitT>1:bo||n);T($('bSit').lastElementChild,s?'起身':P.afloat?'下船':bo?'上船':n&&n.swing?'荡秋千':'坐下');const ic=P.afloat||bo?'#i-boat':'#i-sit',iu=$('bSit').querySelector('use');if(iu.getAttribute('href')!==ic)iu.setAttribute('href',ic);T($('bStroll').lastElementChild,P.afloat?'随波':'漫步');T($('bRun').lastElementChild,P.afloat?'快划':'快走');
  if(P.edge>.6&&!P.toldEdge){P.toldEdge=true;hint('前面是山林深处，没有路了',4);setTimeout(()=>P.toldEdge=false,20000);}
  if(started){for(const p of W.man.poi){const d=Math.hypot(p.x-P.x,p.z-P.z);if(d<11&&!(L.now-placeT[p.n]<150)){placeT[p.n]=L.now;const e=$('place');T(e,p.n);e.classList.add('on');clearTimeout(placeT._);placeT._=setTimeout(()=>e.classList.remove('on'),3200);break;}else if(d<26&&placeT[p.n])placeT[p.n]=Math.max(placeT[p.n],L.now-120);}if((saveT+=.3)>4){saveT=0;save();}}
  if(sheet&&sheet.id==='sMap')pin();if(sheet&&sheet.id==='sView')showQ();}
function travel(x,z,yaw,pitch){$('fade').classList.add('on');clearTimeout(fadeT);fadeT=setTimeout(()=>{P.to(x,z,yaw,pitch);E.jumpCam=true;V.hist0=true;V.expo0=true;fadeT=setTimeout(()=>$('fade').classList.remove('on'),420);},380);}
// ---- panels
function open(id){const e=id&&$(id);if(sheet)sheet.hidden=true;if(!e||sheet===e){sheet=null;$('acts').style.visibility='';return;}sheet=e;e.hidden=false;$('acts').style.visibility=window.innerWidth<700&&window.innerHeight>480?'hidden':'';slowUI();}
function show(v){ui=v;$('hud').classList.toggle('off',!v);$('snap').hidden=v;if(!v){open(null);const n=$('snapNote');n.style.opacity='';setTimeout(()=>{n.style.opacity=0;},4200);}}
function buildUI(){const mk=(p,o,f)=>{for(const [k,n,ic] of o){const b=document.createElement('button');b.dataset.k=k;b.setAttribute('aria-pressed','false');if(ic){b.innerHTML='<svg><use href="#i-'+ic+'"/></svg>';const s=document.createElement('span');s.textContent=n;b.append(s);}else b.textContent=n;b.onclick=()=>{f(k);slowUI();};$(p).append(b);}};
  mk('wx',Object.entries(L.WEATHER).map(([k,v])=>[k,v.n,k]),k=>{we.set(k);});mk('ss',Object.entries(L.SEASONS).map(([k,v])=>[k,v.n]),k=>we.setSeason(k));mk('tq',[[6.4,'清晨'],[12,'正午'],[17.9,'黄昏'],[21.5,'夜里']],h=>we.setHour(+h));
  mk('qs',[[-1,'自动'],...L.LEVELS.map((l,i)=>[i,l.k])],k=>{S.q=+k;for(const b of $('qs').children)press(b,+b.dataset.k===S.q);size(true);save();});for(const b of $('qs').children)press(b,+b.dataset.k===S.q);
  const now=HOST&&HOST.vkMode?HOST.vkMode():'';if(now){$('eng').hidden=false;mk('es',[['rays','Vulkan 硬件光追'],['plain','Vulkan'],['web','网页引擎']],k=>{if(k===now)return;save();HOST.vkPick(k);});for(const b of $('es').children)press(b,b.dataset.k===now);const n=HOST.vkNote();if(n)setTimeout(()=>hint(n,7),1500);}
  $('cAuto').onchange=e=>{we.auto=e.target.checked;we.dwell=Math.min(we.dwell,20);};$('cFlow').onchange=e=>{we.flow=e.target.checked?1:0;};const r=$('rT');r.oninput=()=>{mv.slide=true;we.setHour(+r.value);T($('oT'),clock(we.hour));};r.onchange=()=>{mv.slide=false;};r.onpointerup=r.onpointercancel=()=>{mv.slide=false;};
  $('cRT').checked=S.rt;$('cRT').onchange=e=>{S.rt=e.target.checked;save();};$('cBob').checked=S.bob;$('cBob').onchange=e=>{S.bob=e.target.checked;P.calm=!S.bob;save();};$('cMus').checked=S.music;$('cMus').onchange=e=>{S.music=e.target.checked;save();};$('rS').value=S.sens;$('rS').oninput=e=>{S.sens=+e.target.value;};
  $('chip').onclick=()=>open('sWeather');$('bMap').onclick=()=>open('sMap');$('bView').onclick=()=>open('sView');document.querySelectorAll('.x').forEach(b=>b.onclick=()=>open(null));$('bHide').onclick=()=>show(false);$('bShow').onclick=()=>show(true);$('bShot').onclick=shoot;$('photoX').onclick=()=>{$('photo').hidden=true;last=performance.now();};$('photoS').onclick=keep;
  const snd=()=>{press('bSound',S.sound);$('bSound').querySelector('use').setAttribute('href',S.sound?'#i-sound':'#i-mute');A.mute(!S.sound);};$('bSound').onclick=()=>{S.sound=!S.sound;if(S.sound)A.start();snd();save();};snd();
  $('bRun').onclick=()=>press('bRun',$('bRun').getAttribute('aria-pressed')!=='true');$('bStroll').onclick=()=>{P.stroll(!P.auto);if(P.auto)hint(P.afloat?'绕着湖慢慢划，随时可以自己接手':'沿着步道慢慢走，随时可以自己接手',4);slowUI();};$('bSit').onclick=sit;
  map();slowUI();}
function sit(){if(P.seat){P.leave();}else if(P.afloat){if(!P.alight())hint('离岸还远，划到岸边或码头再下船',4);}else if(P.nearBoat()){P.board();hint('推摇杆划船，靠近岸边或码头就能下船',6);}else{const n=P.near();if(n){P.sit(n);hint(n.swing?'向前推可以荡高一点':'坐一会儿吧，点「起身」继续走',4);}}slowUI();}
// ---- map
function map(){const c=$('mapC'),x=c.getContext('2d'),n=c.width,im=x.createImageData(n,n),d=im.data,H=(i,j)=>W.h((i+.5)/n*640-320,(j+.5)/n*640-320);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const wx=(i+.5)/n*640-320,wz=(j+.5)/n*640-320,h=H(i,j),s=cl(.92+((H(i+1,j)-h)*-.35+(H(i,j+1)-h)*-.35),.45,1.35);let q;const m=k=>W.mask(W.M0,k,wx,wz);if(h<0)q=[62-Math.min(20,-h*6),122-Math.min(40,-h*9),134-Math.min(36,-h*8)];else{const f=W.mask(W.M1,2,wx,wz)*0+m(3),g=[120,146,84],t=[66,98,62],r=[150,146,134];const a=cl(f*1.3,0,1),b=cl(m(2)*1.2,0,1);q=g.map((v,k)=>(v+(t[k]-v)*a)*(1-b)+r[k]*b);const p=cl(m(1),0,1);q=q.map((v,k)=>v+([196,188,164][k]-v)*p*.8);q=q.map(v=>v*s);}const o=(j*n+i)*4;d[o]=q[0];d[o+1]=q[1];d[o+2]=q[2];d[o+3]=255;}x.putImageData(im,0,0);
  const L1=W.man.layout,to=p=>[(p[0]+320)/640*n,(p[1]+320)/640*n];x.lineJoin=x.lineCap='round';x.strokeStyle='#7fb6c4';x.lineWidth=2.4;x.beginPath();L1.stream.forEach((p,i)=>{const q=to(p);i?x.lineTo(q[0],q[1]):x.moveTo(q[0],q[1]);});x.stroke();x.strokeStyle='#f3e3bd';x.lineWidth=2.2;for(const k of ['loop','spur','jp','cp']){x.beginPath();L1[k].forEach((p,i)=>{const q=to(p);i?x.lineTo(q[0],q[1]):x.moveTo(q[0],q[1]);});if(k==='loop')x.closePath();x.stroke();}
  for(const p of W.man.poi){const b=document.createElement('button');b.textContent=p.n;const left=/松林小路|码头|瀑布|篝火营地/.test(p.n);if(left)b.className='left';b.style.left=(p.x+320)/6.4+'%';b.style.top=(p.z+320)/6.4+'%';b.onclick=()=>{open(null);travel(p.x,p.z,p.yaw,p.pitch);};$('pins').append(b);}}
function pin(){const m=$('me');m.style.left=(P.x+320)/6.4+'%';m.style.top=(P.z+320)/6.4+'%';m.style.transform='rotate('+(P.yaw*180/Math.PI).toFixed(0)+'deg)';}
// ---- hands
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.addEventListener('pointerdown',e=>{if(!started||shot)return;if(sheet)open(null);try{canvas.setPointerCapture(e.pointerId);}catch{}const t=e.pointerType!=='mouse';if(t&&!mv.stick&&e.clientX<cw*.46){const x=cl(e.clientX,76,cw*.46),y=cl(e.clientY,76,ch-76);mv.stick={id:e.pointerId,ox:x,oy:y,x:0,y:0,run:false};const s=$('stick');s.style.left=x+'px';s.style.top=y+'px';s.classList.add('on');stick(e);}else if(!mv.look){mv.look={id:e.pointerId,x:e.clientX,y:e.clientY,t:e.timeStamp};mv.vx=mv.vy=0;}});
function stick(e){const s=mv.stick;let dx=e.clientX-s.ox,dy=e.clientY-s.oy;const d=Math.hypot(dx,dy),r=58,m=Math.min(1,d/r);s.run=d>r*1.75;const k=d>1?m/d:0;const c=m<.12?0:(m-.12)/.88/(m||1);s.x=dx*k*c;s.y=-dy*k*c;const el=$('stick');el.classList.toggle('run',s.run);el.firstElementChild.style.transform=`translate(${(dx*k*44).toFixed(1)}px,${(dy*k*44).toFixed(1)}px)`;}
canvas.addEventListener('pointermove',e=>{if(mv.stick&&e.pointerId===mv.stick.id)stick(e);else if(mv.look&&e.pointerId===mv.look.id){const l=mv.look,dx=e.clientX-l.x,dy=e.clientY-l.y,dt=Math.max(.004,(e.timeStamp-l.t)/1000);l.x=e.clientX;l.y=e.clientY;l.t=e.timeStamp;const k=E.fov/ch*2.5*S.sens;P.look(dx*k,-dy*k);const f=Math.min(1,dt*18);mv.vx+=(dx*k/dt-mv.vx)*f;mv.vy+=(-dy*k/dt-mv.vy)*f;}});
const up=e=>{if(mv.stick&&e.pointerId===mv.stick.id){mv.stick=null;$('stick').classList.remove('on','run');}if(mv.look&&e.pointerId===mv.look.id){if(e.timeStamp-mv.look.t>90)mv.vx=mv.vy=0;mv.vx=cl(mv.vx,-3,3);mv.vy=cl(mv.vy,-2,2);mv.look=null;}};canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up);canvas.addEventListener('lostpointercapture',up);
addEventListener('keydown',e=>{if(!started||e.ctrlKey||e.metaKey||e.altKey)return;const f=/^(INPUT)$/.test(e.target.tagName);if(e.code==='Escape'){if(!$('photo').hidden)$('photoX').onclick();else if(!ui)show(true);else open(null);return;}if(f&&/^Arrow|Space/.test(e.code))return;if(/^(Key[WASD]|Arrow|Shift)/.test(e.code)){mv.k[e.code]=true;if(/^Arrow/.test(e.code))e.preventDefault();return;}if(e.repeat)return;const n='123456'.indexOf(e.key);if(n>=0&&e.key){we.set(Object.keys(L.WEATHER)[n]);slowUI();}else if(e.code==='KeyE')sit();else if(e.code==='KeyM')open('sMap');else if(e.code==='KeyH')show(!ui);else if(e.code==='KeyP')shoot();else if(e.code==='KeyT')$('bStroll').onclick();});
addEventListener('keyup',e=>{delete mv.k[e.code];});addEventListener('blur',()=>{mv.k={};});
document.addEventListener('visibilitychange',()=>{if(document.hidden){save();A&&A.ctx&&A.ctx.suspend&&A.ctx.suspend();}else{last=performance.now();if(A&&A.ctx&&S.sound&&started)A.ctx.resume();}});addEventListener('pagehide',save);
boot().catch(e=>{console.error(e);oops(/^shader|^link/.test(e.message)?'这台设备的显卡没能编译好光线追踪程序，打不开山谷。':/Failed to fetch|NetworkError|\d{3}$/.test(e.message)?'场景数据没有下载完，可能是网络断了一下。':'打开山谷时出了点问题。',true);});
}
