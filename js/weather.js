// Time of day, weather and seasons: one set of numbers that every shader, particle and sound reads.
'use strict';
{const L=window.LV;
//            cover dens cirrus dark  fog     mist  rain snow wind  dim  wet snowT thunder bloom
const K=['cover','dens','cirrus','dark','fog','mist','rain','snow','wind','dim','wetT','snowT','thunder','bloom'];
const W=L.WEATHER={
 clear:{n:'晴朗',v:[.34,1.0,.26,0,.00015,0,0,0,.20,0,0,0,0,.045]},
 cloudy:{n:'多云',v:[.66,1.05,.45,.06,.00020,0,0,0,.42,.30,0,0,0,.045]},
 mist:{n:'薄雾',v:[.42,.9,.4,0,.0046,.016,0,0,.07,.25,.30,0,0,.085]},
 rain:{n:'细雨',v:[.93,1.15,.2,.32,.0010,.002,.50,0,.34,.96,1,0,0,.060]},
 storm:{n:'雷雨',v:[1,1.45,0,.62,.0016,.002,1,0,.95,1,1,0,1,.060]},
 snow:{n:'飘雪',v:[.88,.95,.2,.08,.0013,.002,0,1,.16,.90,0,1,0,.070]}};
const SE=L.SEASONS={spring:{n:'春',v:[0,1,1,.55]},summer:{n:'夏',v:[0,.80,1,0]},autumn:{n:'秋',v:[1,.12,.93,0]},winter:{n:'冬',v:[1,0,.05,0]}};
const mix=(a,b,t)=>a+(b-a)*t,sat=x=>Math.max(0,Math.min(1,x)),ss=(a,b,x)=>{x=sat((x-a)/(b-a));return x*x*(3-2*x);};
const LAT=43*Math.PI/180;
L.sunDir=(h,dec)=>{const H=(h-12)/12*Math.PI,d=dec*Math.PI/180;const e=Math.sin(LAT)*Math.sin(d)+Math.cos(LAT)*Math.cos(d)*Math.cos(H);const az=Math.atan2(Math.sin(H),Math.cos(H)*Math.sin(LAT)-Math.tan(d)*Math.cos(LAT));const c=Math.sqrt(Math.max(0,1-e*e));return [-Math.sin(az)*c,e,Math.cos(az)*c];};
// colour of sunlight after the air, same constants as the shader
L.transm=(mu)=>{const Rg=6360,Rt=6460,r=Rg+.25,q=r*r*(mu*mu-1)+Rt*Rt,D=-r*mu+Math.sqrt(q);if(r*r*(mu*mu-1)+Rg*Rg>0&&mu<-.012)return [0,0,0];let t=[0,0,0];const N=32;for(let i=0;i<N;i++){const s=D*((i+.5)/N)**2,ds=D*(((i+1)/N)**2-(i/N)**2),h=Math.max(0,Math.sqrt(r*r+s*s+2*r*s*mu)-Rg);const a=Math.exp(-h/8),b=Math.exp(-h/1.2),o=Math.max(0,1-Math.abs(h-25)/15);t[0]+=(5.802e-3*a+4.44e-3*b+.65e-3*o)*ds;t[1]+=(13.558e-3*a+4.44e-3*b+1.881e-3*o)*ds;t[2]+=(33.1e-3*a+4.44e-3*b+.085e-3*o)*ds;}return t.map(x=>Math.exp(-x));};
L.Weather=class{
  constructor(o={}){this.kind=o.weather||'clear';this.season=o.season||'spring';this.hour=o.hour===undefined?16.7:o.hour;this.c=W[this.kind].v.slice();this.s=SE[this.season].v.slice();this.wet=this.c[10];this.sn=this.c[11];this.wetAir=0;this.auto=true;this.flow=1;this.dwell=100;this.jump=1;this.t=0;this.off=[3100,900,0,0];this.windA=2.5;this.gust=0;this.flash=0;this.bolt=6;this.events=[];this.rainbow=0;this.rate=1/75;this.seen={};this.day=0;}
  // choose by hand: hold it; choose automatic: carry on from here
  set(kind,auto=false){if(kind!==this.kind){this.kind=kind;this.jump=2.5;}this.auto=auto;this.dwell=110;}
  setSeason(s){this.season=s;this.jump=3;} setHour(h){const d=Math.abs(h-this.hour);this.hour=(h+24)%24;if(d>.05)this.jump=Math.max(this.jump,1.2);}
  // what tends to follow what; anything not seen for a while becomes likelier
  next(){const w=this.season==='winter',g={clear:{cloudy:3,mist:1.6},cloudy:{rain:2,clear:1.6,storm:1.4,snow:.25},mist:{clear:2,cloudy:1.4},rain:{clear:2,mist:1.2,storm:.8,cloudy:.8},storm:{rain:1.6,clear:1.6},snow:{cloudy:1.2,clear:1.6}}[this.kind],o={};for(const k in g){const q=w&&(k==='rain'||k==='storm')?'snow':k;if(q===this.kind)continue;o[q]=(o[q]||0)+g[k]*Math.min(3,.4+(this.t-(this.seen[q]??-400))/240);}let s=0;for(const k in o)s+=o[k];let r=Math.random()*s;for(const k in o)if((r-=o[k])<=0)return k;return 'clear';}
  settle(){this.c=W[this.kind].v.slice();this.s=SE[this.season].v.slice();this.wet=this.c[10];this.sn=Math.max(this.c[11],this.season==='winter'?.9:0);this.wetAir=this.c[6];this.jump=0;}
  step(dt){this.t+=dt;this.jump=Math.max(0,this.jump-dt);this.seen[this.kind]=this.t;if(this.auto){this.dwell-=dt;if(this.dwell<0){this.kind=this.next();this.dwell=(/clear|cloudy/.test(this.kind)?65:80)+Math.random()*50;}}
    if(this.flow){const e=L.sunDir(this.hour,12)[1];const h=this.hour+dt*this.rate*this.flow*(e<-.12?2.2:1);if(this.auto&&h>=24){const k=Object.keys(SE);this.setSeason(k[(k.indexOf(this.season)+1)%4]);}this.hour=h%24;}
    const v=W[this.kind].v,k=1-Math.exp(-dt/7),k2=1-Math.exp(-dt/3.5);for(let i=0;i<K.length;i++){if(i===6||i===7){const q=v[i]*ss(.58,.84,this.c[0]);this.c[i]+=(q-this.c[i])*(q>this.c[i]?k*1.2:k2);}else this.c[i]+=(v[i]-this.c[i])*k;}const sv=SE[this.season].v;for(let i=0;i<4;i++)this.s[i]+=(sv[i]-this.s[i])*(1-Math.exp(-dt/6));
    const c=this.c;// the ground takes its time: rain soaks in before it stands in puddles, snow settles in about a minute and a half and melts as slowly
    const wt=c[6]>.03?1:Math.min(v[10],.3),wv=c[6]>.03?.012+c[6]*.034:.012;this.wet+=Math.max(-dt/75*(1-c[0]*.4),Math.min(dt*wv,wt-this.wet));const wi=this.season==='winter',st=v[11]?1:wi?.9:0,up=Math.max(c[7]/85,wi&&this.sn<.9?1/70:0),dn=(1+c[6]*1.6-c[0]*.35)/75;this.sn+=Math.max(-dt*dn,Math.min(dt*up,st-this.sn));this.wetAir+=(c[6]-this.wetAir)*(1-Math.exp(-dt/(c[6]>this.wetAir?4:30)));
    const w=c[8];this.gust+=dt*(.35+w*1.5);this.windA=2.5+.5*Math.sin(this.t*.013)+.25*Math.sin(this.t*.031);const wx=Math.cos(this.windA),wz=Math.sin(this.windA);const cs=(9+w*42)*dt*1.6;this.off[0]-=wx*cs;this.off[1]-=wz*cs;this.off[2]=(this.off[2]+dt*.00055)%1;
    this.flash*=Math.exp(-dt*7);if(c[12]>.35){this.bolt-=dt;if(this.bolt<0){this.bolt=5+Math.random()*13;this.flash=1;this.off[3]=Math.random();this.again=.12+Math.random()*.1;this.events.push({type:'thunder',d:.4+Math.random()*3.2});}}if(this.again>0){this.again-=dt;if(this.again<=0)this.flash=Math.max(this.flash,.8);}}
  // everything the renderer wants to know
  env(E){const c=this.c,h=this.hour,sun=L.sunDir(h,this.season==='winter'?-14:this.season==='summer'?20:this.season==='autumn'?-4:12),moon=L.sunDir(h+12.4,4);const el=sun[1];const night=ss(.03,-.16,el);E.sun=sun;E.moon=moon;E.night=night;E.hour=h;
    const over=ss(.55,.98,c[0]*Math.min(1.1,c[1]));const drift=.5+.5*Math.sin(this.t*.061+1.3)*Math.sin(this.t*.037+.4);const part=ss(.45,.70,c[0])*(1-over);const through=(1-.985*over)*(1-part*.72*ss(.35,.75,drift));
    const useSun=el>-.035;E.sunUp=useSun?1:0;let Lc;if(useSun){const T=L.transm(Math.max(el,-.01));const f=ss(-.035,.045,el);Lc=T.map((x,i)=>x*22*f*through);E.L=sun;E.disc=mix(.008,.035,over);}else{const f=ss(-.05,-.16,el)*ss(.03,.25,moon[1])*through;Lc=[.115*f,.150*f,.215*f];E.L=moon;E.disc=.010;}
    if(E.L[1]<.03){const y=.03,k=Math.sqrt((1-y*y)/(E.L[0]**2+E.L[2]**2));E.L=[E.L[0]*k,y,E.L[2]*k];}
    E.Lc=Lc;const day=ss(-.10,.35,el);const g=[.085,.10,.045].map((a,i)=>mix(a,[.7,.75,.8][i],this.sn*.8));const sk=[3.1,3.9,5.4].map((x,i)=>x*(day*.75+.03*ss(-.12,.02,el))*mix(1,[1.0,.82,.62][i]*.8,over)+[.006,.008,.014][i]*night);E.amb=g.map((a,i)=>a/Math.PI*(Lc[i]*Math.max(0,E.L[1])*.8+sk[i]));
    const wx=Math.cos(this.windA),wz=Math.sin(this.windA);E.wind=[wx,wz,c[8],this.gust];const puddle=ss(.45,1,this.wet)*(1-this.sn);E.wet=[this.wet*(1-this.sn*.8),this.sn,c[6],puddle];const morn=ss(7.6,5.2,h)*ss(3.5,4.8,h)*(1-c[6]);E.fog=[c[4],mix(.011,.028,c[5]>0?1:0),0,c[5]+morn*.006];E.fog[0]+=morn*.0005;E.snowing=c[7];
    E.cloud=[c[0],c[1],c[2],c[3]];E.cloudOff=this.off.slice();E.seasonV=this.s;E.season=this.season+Math.round(this.s[0]*12)+'/'+Math.round(this.s[3]*8)+'/'+Math.round(this.sn*10)+'/'+Math.round(this.wet*4);E.lamps=ss(.16,.02,el+over*-.10);E.flash=this.flash;
    E.rainbow=ss(.10,.35,this.wetAir)*(1-ss(.12,.5,c[6]))*ss(.03,.10,el)*ss(.72,.58,el)*(1-over);this.rainbow=E.rainbow;E.wetAir=this.wetAir;E.shade=part;
    E.key=mix(mix(.62,1.05,ss(.35,.02,el)),7.5,night)*mix(1,1.35,over*(1-night))*(1+.32*this.sn*(1-night));E.bloom=c[13]+night*.04;E.vig=.36;E.sat=mix(1.10,.98,over);E.warm=ss(.45,.05,el)*(1-night)*(1-over)*.45-night*1.1;E.fill=1+1.1*ss(.10,-.03,el)*(1-.75*night)+1.1*night*over;E.jump=this.jump;return E;}
};
}
