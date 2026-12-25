// Every sound is synthesised here: wind, birds, water, rain, thunder, night insects, fire, footsteps, and a slow soft pad.
'use strict';
{const L=window.LV;const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x;
L.Audio=class{
  constructor(W){this.W=W;this.on=false;this.t=0;this.next={bird:2,owl:8,frog:3,drop:0,chime:4,crk:0,duck:14};this.stream=W.man.layout.stream;this.muted=false;}
  // must be called from a tap
  start(){if(this.ctx){this.ctx.resume&&this.ctx.resume();this.on=true;return;}const C=window.AudioContext||window.webkitAudioContext;if(!C)return;const c=this.ctx=new C({latencyHint:'playback'});this.on=true;
    const m=this.master=c.createGain();m.gain.value=0;const lim=c.createDynamicsCompressor();lim.threshold.value=-14;lim.ratio.value=5;lim.attack.value=.004;lim.release.value=.22;m.connect(lim);lim.connect(c.destination);
    // noise beds
    const len=c.sampleRate*4|0,mk=(f)=>{const b=c.createBuffer(2,len,c.sampleRate);for(let ch=0;ch<2;ch++)f(b.getChannelData(ch));const n=c.sampleRate*.25|0,e=c.sampleRate*3.7|0,a=c.sampleRate*.3|0;for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch);for(let i=0;i<n;i++){const k=i/n;d[e-n+i]=d[e-n+i]*Math.sqrt(1-k)+d[a-n+i]*Math.sqrt(k);}}return b;};
    this.white=mk(d=>{for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;});this.pink=mk(d=>{let a=0,b=0,e=0,g=0;for(let i=0;i<d.length;i++){const w=Math.random()*2-1;a=.99765*a+w*.0990460;b=.96300*b+w*.2965164;e=.57000*e+w*1.0526913;d[i]=(a+b+e+w*.1848)*.22;}});this.brown=mk(d=>{let a=0;for(let i=0;i<d.length;i++){a=(a+.02*(Math.random()*2-1))/1.02;d[i]=a*3.2;}});
    // small stereo room made of decaying noise
    const ir=c.createBuffer(2,c.sampleRate*2.6|0,c.sampleRate);for(let ch=0;ch<2;ch++){const d=ir.getChannelData(ch);let y=0;for(let i=0;i<d.length;i++){const t=i/c.sampleRate;y+=((Math.random()*2-1)-y)*Math.max(.08,.6-t*.35);d[i]=y*Math.exp(-t*2.6)*(t<.012?0:1);}}const rv=this.rev=c.createConvolver();rv.buffer=ir;const rg=c.createGain();rg.gain.value=.55;rv.connect(rg);rg.connect(m);
    const bed=(buf,type,f,q=.7,rate=1)=>{const s=c.createBufferSource();s.buffer=buf;s.loop=true;s.loopStart=.3;s.loopEnd=3.7;s.playbackRate.value=rate;const fl=c.createBiquadFilter();fl.type=type;fl.frequency.value=f;fl.Q.value=q;const g=c.createGain();g.gain.value=0;const p=c.createStereoPanner?c.createStereoPanner():c.createGain();s.connect(fl);fl.connect(g);g.connect(p);p.connect(m);s.start(0,.3+Math.random()*3);return {g:g.gain,f:fl.frequency,p:p.pan,v:0};};
    this.b={wind:bed(this.pink,'bandpass',420,.6,.8),leaf:bed(this.pink,'highpass',2600,.4,1.05),lake:bed(this.brown,'lowpass',520,.5,.9),stream:bed(this.pink,'bandpass',1500,.45,1.1),stream2:bed(this.brown,'bandpass',480,.8,1.3),fall:bed(this.pink,'lowpass',2600,.3,.95),rain:bed(this.white,'highpass',2100,.3,.9),rain2:bed(this.pink,'bandpass',900,.5,1.2),roof:bed(this.pink,'bandpass',1500,1.2,.7),fire:bed(this.brown,'bandpass',260,.7,1.4),night:bed(this.white,'bandpass',4650,26,1)};
    const lfo=c.createOscillator(),lg=c.createGain();lfo.frequency.value=17;lg.gain.value=.5;lfo.connect(lg);this.trem=c.createGain();this.trem.gain.value=.5;lg.connect(this.trem.gain);lfo.start();}
  mute(v){this.muted=v;}
  env(g,t,a,p,d,r){g.setValueAtTime(0,t);g.linearRampToValueAtTime(p,t+a);g.setValueAtTime(p,t+a+d);g.exponentialRampToValueAtTime(.0001,t+a+d+r);}
  out(pan=0,wet=.4,vol=1){const c=this.ctx,g=c.createGain();g.gain.value=vol;const p=c.createStereoPanner?c.createStereoPanner():c.createGain();if(p.pan)p.pan.value=cl(pan,-1,1);g.connect(p);p.connect(this.master);if(wet>0){const w=c.createGain();w.gain.value=wet;p.connect(w);w.connect(this.rev);}return g;}
  tone(o,t,f,dur,vol,{type='sine',a=.008,to=f,mid=0,vib=0,vr=0}={}){const c=this.ctx,s=c.createOscillator(),g=c.createGain();s.type=type;s.frequency.setValueAtTime(f,t);if(mid)s.frequency.linearRampToValueAtTime(mid,t+dur*.45);s.frequency.linearRampToValueAtTime(to,t+dur);if(vib){const l=c.createOscillator(),lg=c.createGain();l.frequency.value=vr;lg.gain.value=vib;l.connect(lg);lg.connect(s.frequency);l.start(t);l.stop(t+dur+.05);}this.env(g.gain,t,a,vol,Math.max(0,dur*.35),dur*.6);s.connect(g);g.connect(o);s.start(t);s.stop(t+dur+.08);}
  burst(o,t,f,q,dur,vol,type='bandpass',a=.003,buf=this.white){const c=this.ctx,s=c.createBufferSource();s.buffer=buf;const fl=c.createBiquadFilter();fl.type=type;fl.frequency.value=f;fl.Q.value=q;const g=c.createGain();this.env(g.gain,t,a,vol,0,dur);s.connect(fl);fl.connect(g);g.connect(o);s.start(t,Math.random()*3);s.stop(t+a+dur+.05);}
  // five small songs, loosely after thrush, tit, finch, warbler and cuckoo
  bird(k,pan,v){const t=this.ctx.currentTime+.05,o=this.out(pan,.9,v),R=Math.random;if(k===0){let q=t;const n=3+R()*3|0;for(let i=0;i<n;i++){const f=2100+R()*1500,d=.10+R()*.12;this.tone(o,q,f,d,.10,{to:f*(.8+R()*.45),mid:f*(1+R()*.25)});q+=d+.05+R()*.09;}for(let i=0;i<5;i++)this.tone(o,q+i*.045,4300+R()*900,.035,.035);}
    else if(k===1){const f=3900+R()*500;for(let i=0;i<3+R()*3;i++){this.tone(o,t+i*.30,f,.10,.07,{to:f*.98});this.tone(o,t+i*.30+.13,f*.80,.12,.065);}}
    else if(k===2){let f=4600+R()*600,q=t;for(let i=0;i<9;i++){this.tone(o,q,f,.055,.06,{to:f*.86});q+=.085-i*.002;f*=.955;}this.tone(o,q+.02,f*1.3,.20,.07,{to:f*.8,mid:f*1.5});}
    else if(k===3){let q=t;const f=2900+R()*600;for(let i=0;i<14;i++)this.tone(o,q+i*.058,f*(i&1?1.16:1),.045,.045+.002*i);q+=.9;this.tone(o,q,f*.9,.34,.075,{to:f*.72,vib:40,vr:26});}
    else for(let i=0;i<3;i++){this.tone(o,t+i*1.25,667,.20,.12,{a:.03,to:655});this.tone(o,t+i*1.25+.36,540,.30,.12,{a:.03,to:528});}}
  owl(pan,v){const t=this.ctx.currentTime+.05,o=this.out(pan,1.1,v);const f=392;[[0,.22],[.42,.14],[.62,.55]].forEach(([q,d])=>this.tone(o,t+q,f,d,.13,{a:.05,to:f*.94,vib:5,vr:7}));}
  frog(pan,v){const t=this.ctx.currentTime+.02,o=this.out(pan,.5,v),f=500+Math.random()*420,n=4+Math.random()*5|0;for(let i=0;i<n;i++)this.tone(o,t+i*.052,f,.035,.05,{type:'triangle',a:.004,to:f*1.25});}
  duck(pan,v){const t=this.ctx.currentTime+.02,o=this.out(pan,.5,v);for(let i=0;i<2+Math.random()*3;i++){this.tone(o,t+i*.27,430,.13,.05*(1-i*.15),{type:'sawtooth',to:300,mid:480});this.burst(o,t+i*.27,1400,3,.10,.05);}}
  thunder(d,v){const c=this.ctx,t=c.currentTime+d*1.6+.1,o=this.out((Math.random()-.5)*.8,.9,v);if(d<1.2){this.burst(o,t,1900,.4,.30,.30*(1.4-d),'bandpass',.002);this.burst(o,t+.06,700,.4,.6,.45*(1.4-d));}for(let i=0;i<5;i++)this.burst(o,t+.08+i*(.35+Math.random()*.4),70+Math.random()*90,.5,1.6+Math.random()*1.6,1.1/(1+i*.5),'lowpass',.10+.1*i,this.brown);}
  step(s,v){if(!this.live())return;const t=this.ctx.currentTime+.005,R=Math.random,o=this.out((this.foot=-(this.foot||.12)),s==='wood'?.16:.05,v*.9);const b=(...a)=>this.burst(o,...a);
    if(s==='wood'){this.tone(o,t,118+R()*26,.10,.30,{to:72,a:.003});b(t,420+R()*160,1.6,.07,.20);b(t+.03,1500,1.2,.03,.035);}
    else if(s==='stone'){b(t,1300+R()*500,.9,.05,.16);b(t,260,1.,.06,.20,'lowpass');}
    else if(s==='gravel'){for(let i=0;i<5;i++)b(t+i*.018+R()*.012,2200+R()*2400,1.6,.03,.10*R()+.04);b(t,300,.8,.07,.14,'lowpass');}
    else if(s==='oar'){b(t,520+R()*160,.9,.34,.17,'bandpass',.05);b(t+.10,1900+R()*500,.7,.30,.050,'bandpass',.05);this.tone(o,t+.02,196+R()*24,.13,.035,{type:'triangle',to:150,a:.02});for(let i=0;i<4;i++)this.tone(o,t+.62+i*.10+R()*.06,900+R()*900,.045,.012,{to:1500+R()*700});}
    else if(s==='water'){b(t,700+R()*300,1.1,.20,.22,'bandpass',.012);b(t+.05,2400,.7,.22,.09,'bandpass',.02);this.tone(o,t+.04,420+R()*200,.10,.05,{to:900});}
    else if(s==='leaves'){for(let i=0;i<4;i++)b(t+i*.026+R()*.02,3000+R()*2600,.8,.05,.05+.05*R());b(t,190,.8,.08,.16,'lowpass');}
    else if(s==='snow'){b(t,1100+R()*300,.9,.11,.16,'bandpass',.02);b(t+.07,1900,1.1,.07,.08);}
    else if(s==='grass'){b(t,2600+R()*900,.5,.11,.055,'bandpass',.018);b(t,150,.8,.07,.13,'lowpass');}
    else{b(t,900+R()*400,.6,.06,.075);b(t,170,.9,.08,.22,'lowpass');}}
  click(){if(!this.live())return;const t=this.ctx.currentTime+.005,o=this.out(0,.08,.8);this.burst(o,t,3200,1.4,.018,.22);this.burst(o,t+.075,1900,1.2,.03,.18);}
  plop(pan,v){if(!this.live())return;const t=this.ctx.currentTime+.01,o=this.out(pan,.35,v);this.burst(o,t,620,.9,.16,.30,'bandpass',.004);this.burst(o,t+.03,2100,.7,.20,.09,'bandpass',.01);this.tone(o,t+.03,300,.12,.10,{to:760});this.tone(o,t+.17,420,.07,.04,{to:980});}
  live(){return this.ctx&&this.on&&!this.muted&&this.ctx.state==='running';}
  // music: single slow notes from a warm pentatonic set, never a loop
  chime(night){const c=this.ctx,t=c.currentTime+.05,S=night?[146.8,174.6,220,261.6,329.6]:[196,246.9,293.7,329.6,392];const n=1+(Math.random()<.45)+(Math.random()<.2);const o=this.out((Math.random()-.5)*.7,1.0,.5);for(let i=0;i<n;i++){const f=S[Math.random()*S.length|0]*(Math.random()<.25?2:1),q=t+i*(.35+Math.random()*.9);this.tone(o,q,f,3.8,.050,{a:.05});this.tone(o,q,f*2.001,2.4,.014,{a:.03});this.tone(o,q,f*3.003,1.1,.005,{a:.01});}if(Math.random()<.5)this.tone(o,t,S[0]/2,6.5,.055,{a:1.6});}
  update(E,we,dt,o={}){if(!this.ctx)return;const c=this.ctx,now=c.currentTime,W=this.W,m=W.man;const set=(b,v,f,p)=>{b.g.setTargetAtTime(v,now,.35);if(f)b.f.setTargetAtTime(f,now,.5);if(p!==undefined&&b.p)b.p.setTargetAtTime(cl(p,-.9,.9),now,.2);};this.master.gain.setTargetAtTime(this.on&&!this.muted?.85:0,now,.15);if(!this.on)return;
    const [x,y,z]=E.cam,yaw=E.yaw,panOf=(px,pz)=>{const dx=px-x,dz=pz-z,d=Math.hypot(dx,dz)||1;return (Math.cos(yaw)*dx+Math.sin(yaw)*dz)/d*Math.min(1,d/6)*.75;};
    const g=.5+.5*Math.sin(this.t*.37)*Math.sin(this.t*.23+1.7)+.2*Math.sin(this.t*.9);this.t+=dt;const w=E.wind[2];const wood=W.mask(W.M0,3,x,z);const inside=o.inside?1:0,k=1-.62*inside;
    set(this.b.wind,(.05+w*.34)*(.55+.6*g)*k,260+w*420+g*160);set(this.b.leaf,(.006+w*.085)*(.4+.8*g)*(.4+.8*wood)*(E.seasonV[2]*.8+.2)*k);
    let ls=1e9,lx=0,lz=0;for(let i=0;i<24;i++){const a=i/24*6.283;for(const r of [3,9,20,40])if(r<ls&&W.h(x+Math.cos(a)*r,z+Math.sin(a)*r)<-.05&&Math.max(Math.abs(x+Math.cos(a)*r),Math.abs(z+Math.sin(a)*r))<230){ls=r;lx=x+Math.cos(a)*r;lz=z+Math.sin(a)*r;}}if(W.h(x,z)<.1)ls=1.5;set(this.b.lake,ls<1e8?.16*(.55+.45*Math.sin(this.t*.8))*(.6+w)/(1+(ls/9)**2):0,360+140*Math.sin(this.t*.6),ls<1e8&&ls>2?panOf(lx,lz):0);
    let sd=1e9,sp=null;for(let i=0;i<this.stream.length;i+=4){const q=this.stream[i],d=(q[0]-x)**2+(q[1]-z)**2;if(d<sd){sd=d;sp=q;}}sd=Math.sqrt(sd);const sv=1/(1+(sd/7)**2);set(this.b.stream,.17*sv*k,1300+260*Math.sin(this.t*1.7),panOf(sp[0],sp[1]));set(this.b.stream2,.20*sv*k,430+120*Math.sin(this.t*2.3),panOf(sp[0],sp[1]));
    const f=m.fall.p,fd=Math.hypot(f[0]-x,(f[1]-8-y)*.6,f[2]-z);set(this.b.fall,.62/(1+(fd/15)**2)*k,900+2600/(1+(fd/26)**2),panOf(f[0],f[2]));
    const r=E.wet[2];set(this.b.rain,.105*r*(1-.75*inside));set(this.b.rain2,.16*r*k,800+300*g);set(this.b.roof,(inside?.26:o.roof?.14:0)*r);
    let fi=0,fp=0;for(const q of m.fires||[]){const d=Math.hypot(q[0]-x,q[1]-y,q[2]-z);const a=1/(1+(d/2.6)**2);if(a>fi){fi=a;fp=panOf(q[0],q[2]);}}set(this.b.fire,.20*fi,240+60*g,fp);
    const nt=E.night*(1-cl(r*3))*(1-E.wet[1])*(1-E.seasonV[0]*.6);this.b.night.g.setTargetAtTime(nt*.30*(.55+.45*Math.sin(this.t*39))*(Math.sin(this.t*.7)>-.4?1:.15),now,.02);
    if(!this.live())return;const N=this.next,R=Math.random;for(const q in N)N[q]-=dt;const calmAir=(1-cl(r*2.5))*(1-cl((w-.5)*2.5))*(1-E.wet[1]*.75);
    if(N.bird<0){N.bird=1.2+R()*6/(.35+wood+.3*E.sunUp);const day=cl((E.sun[1]+.06)*6)*calmAir;if(day>.1&&R()<day)this.bird(R()<.06?4:R()*4|0,R()*1.8-.9,(.12+.55*R()*R())*day*(inside?.35:1));}
    if(N.owl<0){N.owl=16+R()*26;if(E.night>.6&&calmAir>.6)this.owl(R()*1.6-.8,.35+R()*.3);}
    if(N.frog<0){N.frog=.5+R()*2.6;if(E.night>.35&&ls<41&&calmAir>.4&&E.wet[1]<.2)this.frog(panOf(lx,lz)+R()*.6-.3,.5*E.night/(1+(ls/16)**2));}
    if(N.duck<0){N.duck=12+R()*24;const j=m.jet,d=Math.hypot(j.x-34-x,j.z+20-z);if(E.night<.5&&d<120)this.duck(panOf(j.x-34,j.z+20),.35/(1+(d/40)**2));}
    if(N.crk<0){N.crk=.04+R()*.32;if(fi>.03)this.burst(this.out(fp,.1,fi),c.currentTime+.01,900+R()*3200,2.5,.015+R()*.03,.10+R()*.25);}
    if(N.chime<0){N.chime=5+R()*9;if(o.music!==false)this.chime(E.night>.5);}}
  event(e){if(this.live()&&e.type==='thunder')this.thunder(e.d,.55+.35*Math.random());}
};
}
