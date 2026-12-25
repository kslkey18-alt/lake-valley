// Stands in for the WebGL renderer when the phone app draws the valley itself: decides what moves, packs one frame into numbers, sends them on.
'use strict';
{const L=window.LV,M4=L.M4,F=L.FIELDS;
L.Native=function(W,link){this.W=W;this.link=link;this.u=new Float32Array(F.length*4);this.li=new Float32Array(L.NL*8);this.frameNo=0;this.first=true;const at={};F.forEach((n,i)=>{at[n]=i*4;});
  this.R={set:(n,...v)=>{const o=at[n];for(let i=0;i<v.length;i++)if(v[i]!==undefined)this.u[o+i]=v[i];},light:(i,x,y,z,r,a,b,c,k)=>{this.li.set([x,y,z,r],i*4);this.li.set([a,b,c,k],L.NL*4+i*4);},flushFrame(){},gl:{}};
  if(!W.M){W.M=W.man.mesh.map((m,id)=>({...m,id,lods:m.L}));W.byName={};for(const m of W.M)W.byName[m.name]=m;}W.boatPr=W.boatPr||1;{const w=W.man.brook;this.t={};this.noW=1;this.brook={uW:[w.x0,w.z0,1/(w.nx*w.d),1/(w.nz*w.d)]};this.fallP=[...w.mid,w.dt];this.fallP2=[w.nu,w.nt,W.man.fall.pool[1],0];}this.dynL=[];this.buckets=W.M.map((m,id)=>[0,1,2].map(l=>({push:(...a)=>{this.dynL.push([id,l,...a,...(m.rock||[0,0,0,0])]);}})));this.bird={a:new Float32Array(8*96)};this.initMoving();};
L.Native.prototype=Object.create(L.Render.prototype);const N=L.Native.prototype;
N.resize=function(ow,oh,q){this.q=q;this.ow=ow;this.oh=oh;const s=Math.min(q.scale,Math.sqrt(q.mp*1e6/(ow*oh)));this.w=Math.max(64,Math.round(ow*s));this.h=Math.max(64,Math.round(oh*s));this.hist0=true;this.link.size(ow,oh,[q.scale,q.mp,q.sd,q.ao,q.sh,q.sr,q.rd,q.rc,q.gr,q.gp,q.st,q.env,q.es,q.gd,q.gg,q.lod,q.tw]);};
N.pack=function(E){const V=M4.view(E.cam,E.yaw,E.pitch,E.roll||0),Pj=M4.persp(E.fov,this.w/this.h,.08,7000);this.pl=this.planes(M4.mul(Pj,V));E.fovK=Math.min(1.6,1.15/E.fov*Math.sqrt(this.h/900+.3));this.fields(E);
  if(E.lights)for(let i=0;i<L.NL;i++){const l=E.lights[i];l?this.R.light(i,...l):this.R.light(i,0,-99,0,1,0,0,0,0);}
  this.dynL.length=0;this.moving(E);{const b=this.dyn.boat;if(Math.hypot(b.x-E.cam[0],b.z-E.cam[2])<420)this.buckets[b.k][0].push(b.x,b.y,b.z,b.s,b.yaw,b.r,1,0);const s=this.dyn.swing;this.dynL.push([s.k,-1,0,0,0,0,0,0,0,0,...s.M.rock]);}
  const A=this.air(E),D=this.dynL,nb=this.birdN+this.flyN,o=new Float32Array(24+this.u.length+this.li.length+D.length*14+A.length*11+nb*8);const flag=(E.all||this.first?1:0)|(E.noSlow?2:0)|(E.still?8:0)|(this.hist0?16:0);
  o.set([flag,E.yaw,E.pitch,E.roll||0,E.fov,E.time,E.dt||.016,E.jump||0,this.key(E.season),E.bloom,E.vig,E.sat,E.warm,E.sharp===undefined?.12:E.sharp,D.length,A.length,this.birdN,this.flyN]);let p=24;o.set(this.u,p);p+=this.u.length;o.set(this.li,p);p+=this.li.length;for(const d of D){o.set(d,p);p+=14;}for(const [ty,n,a,q,q2] of A){o.set([ty,n,a,...q,...q2],p);p+=11;}o.set(this.bird.a.subarray(0,nb*8),p);this.hist0=false;this.first=false;this.frameNo++;return o;};
N.key=s=>{let h=7;for(const c of String(s))h=(h*31+c.charCodeAt(0))%65521;return h;};
N.frame=function(E){this.link.frame(this.pack(E));};
N.init=function(){};N.ready=()=>1;
}
