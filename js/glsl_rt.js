// Ray tracing in fragment shaders. A ray walks a 128x128 grid of 5 m cells; each cell lists the things standing in it.
// Trees are opacity volumes (leaf and wood extinction), buildings and rocks are triangle BVHs, the ground is the height field itself.
'use strict';
{const L=window.LV,S=L.S;
S.rt=`uniform highp usampler2D tGrid,tRef;uniform sampler2D tInst,tBvh;uniform sampler3D tVol;
#define CELL 5.
#define GN 128
const float hQ=1./200.;
vec4 instT(int i){return texelFetch(tInst,ivec2(i&255,i>>8),0);}
vec4 bvhT(int i){return texelFetch(tBvh,ivec2(i&511,i>>9),0);}
struct Ray{vec3 o,d;};
Ray toLocal(vec4 A,vec4 B,vec3 o,vec3 d){vec3 p=(o-A.xyz)/A.w,q=d/A.w;return Ray(vec3(B.x*p.x-B.y*p.z,p.y,B.y*p.x+B.x*p.z),vec3(B.x*q.x-B.y*q.z,q.y,B.y*q.x+B.x*q.z));}
vec2 slab(vec3 o,vec3 d,vec3 lo,vec3 hi){vec3 iv=1./(d+vec3(equal(d,vec3(0.)))*1e-7);vec3 a=(lo-o)*iv,b=(hi-o)*iv;vec3 m=min(a,b),M=max(a,b);return vec2(max(max(m.x,m.y),m.z),min(min(M.x,M.y),M.z));}
// closest triangle; any=true stops at the first one
bool bvhHit(int root,Ray r,inout float tmax,bool any,out vec4 hn){vec3 iv=1./(r.d+vec3(equal(r.d,vec3(0.)))*1e-7);int i=root;int end=root+int(bvhT(root*2).w);bool hit=false;hn=vec4(0.,1.,0.,0.);
 for(int s=0;s<220&&i<end;s++){vec4 a=bvhT(i*2),b=bvhT(i*2+1);vec3 p=(a.xyz-r.o)*iv,q=(b.xyz-r.o)*iv;vec3 m=min(p,q),M=max(p,q);float t0=max(max(m.x,m.y),max(m.z,0.)),t1=min(min(M.x,M.y),min(M.z,tmax));
  if(t0>t1){i=root+int(a.w);continue;}
  if(b.w>0.){int e=int(b.w);int n=e&7,f=e>>3;for(int k=0;k<n;k++){int j=f+k*3;vec4 v=bvhT(j),e1=bvhT(j+1),e2=bvhT(j+2);vec3 h=cross(r.d,e2.xyz);float dt=dot(e1.xyz,h);if(abs(dt)<1e-9)continue;float f1=1./dt;vec3 s1=r.o-v.xyz;float u=f1*dot(s1,h);if(u<0.||u>1.)continue;vec3 g=cross(s1,e1.xyz);float w=f1*dot(r.d,g);if(w<0.||u+w>1.)continue;float t=f1*dot(e2.xyz,g);if(t>1e-3&&t<tmax){tmax=t;hit=true;hn=vec4(cross(e1.xyz,e2.xyz),v.w);if(any)return true;}}
   i=root+int(a.w);}else i++;}
 return hit;}
float dec(uint v){return float(v)*hQ-20.;}
// the rowing boat moves, so it stands outside the grid: one bounding sphere, then its triangles
bool boatHit(vec3 o,vec3 d,inout float tm,bool any,out vec4 hn){hn=vec4(0.,1.,0.,0.);if(u_boat.w<.5)return false;vec3 c=u_boat.xyz+vec3(0.,.3,0.)-o;float b=dot(c,d);if(dot(c,c)-b*b>4.6||b<-2.2||b-2.2>tm)return false;vec4 B=vec4(u_boat2.xyz,0.);int pr=int(B.z);vec4 P0=instT(pr),P1=instT(pr+1);Ray r=toLocal(vec4(u_boat.xyz,1.),B,o,d);vec2 s=slab(r.o,r.d,P0.xyz,P1.xyz);if(s.y<max(s.x,0.)||s.x>tm)return false;return bvhHit(int(P1.w),r,tm,any,hn);}
// fraction of light that gets through along the ray
float rtShadow(vec3 o,vec3 d,float jit,float tmax,float lod,int maxc){float T=1.;vec2 p=(o.xz+320.)/CELL,v=d.xz/CELL;v+=vec2(equal(v,vec2(0.)))*1e-6;vec2 iv=1./v;float mv=max(abs(v.x),abs(v.y));float t=0.;{float tb=tmax;vec4 hb;if(boatHit(o,d,tb,true,hb))return 0.;}
 for(int i=0;i<maxc;i++){vec2 q=p+v*(t+1e-3);if(q.x<0.||q.y<0.||q.x>=float(GN)||q.y>=float(GN))break;ivec2 c=ivec2(q);uvec4 g=texelFetch(tGrid,c,0);float y=o.y+d.y*t;if(y>dec(g.a)&&d.y>0.)break;vec2 e=(vec2(c)+step(0.,v)-p)*iv;float t1=max(min(e.x,e.y),t+1e-3);int n=int(g.g&31u),sk=int(g.g>>5);
  if(n==0){if(sk>1)t1=max(t1,t+float(sk-1)/mv);}
  else if(min(y,o.y+d.y*t1)<dec(g.b)){float te=min(t1,tmax);for(int k=0;k<n;k++){int id=int(texelFetch(tRef,ivec2((int(g.r)+k)&511,(int(g.r)+k)>>9),0).r);vec4 A=instT(id*2),B=instT(id*2+1);int pr=int(B.z);vec4 P0=instT(pr),P1=instT(pr+1);Ray r=toLocal(A,B,o,d);
    if(P0.w>0.){vec2 s=slab(r.o,r.d,P0.xyz,P0.xyz+P1.xyz*P0.w);s=vec2(max(s.x,t),min(s.y,te));float l=s.y-s.x;if(l<=0.)continue;vec4 P2=instT(pr+2);float m=clamp(ceil(l*2.4),1.,9.),dt=l/m;float od=0.;vec3 a=((r.o+r.d*(s.x+dt*jit)-P0.xyz)/P0.w+P2.xyz),b=r.d*dt/P0.w;vec3 sc=1./vec3(textureSize(tVol,0));for(float z=0.;z<m;z++){vec2 w=textureLod(tVol,(a+b*z)*sc,lod).rg;w*=w;od+=w.x*4.*mix(1.,u_season.z,P1.w)+w.y*40.;}T*=exp(-od*dt);}
    else{vec2 s=slab(r.o,r.d,P0.xyz,P1.xyz);if(s.y<max(s.x,t)||s.x>te)continue;float tm=te;vec4 hn;if(bvhHit(int(P1.w),r,tm,true,hn))return 0.;}
    if(T<.02)return 0.;}}
  if(t1>=tmax)break;t=t1;}
 return T;}
`;
S.lightmap=`uniform sampler2D tSunMap,tTS,tTSo,tNoise;
float terrSun(vec3 p){float s=max(abs(p.x),abs(p.z))<315.?textureLod(tTS,p.xz/640.+.5,0.).r:textureLod(tTSo,p.xz/5120.+.5,0.).r;float w=max(abs(p.x),abs(p.z))<315.?.35:7.;float c=smoothstep(.36,.56,textureLod(tNoise,(p.xz+uL.xz/uL.y*-p.y+u_cloudOff.xy)*.00062,1.).r+.12*(textureLod(tNoise,(p.xz+u_cloudOff.xy)*.0021,0.).g-.5));return smoothstep(-w,w,p.y-s+w*.4)*mix(1.,.12+.88*c,u_misc.w);}
`;
S.lightmapC=S.lightmap.replace(',tTSo','').replace(/max\(abs\(p\.x\),abs\(p\.z\)\)<315\.\?textureLod\(tTS,p\.xz\/640\.\+\.5,0\.\)\.r:textureLod\(tTSo,p\.xz\/5120\.\+\.5,0\.\)\.r/,'textureLod(tTS,p.xz/640.+.5,0.).r').replace(/max\(abs\(p\.x\),abs\(p\.z\)\)<315\.\?\.35:7\./,'.35');
// what a traced ray sees: ground, trees, buildings, mountains and sky, already lit
S.rtShade=S.season+`uniform sampler2D tAlb,tNrm,tEnv,tMnt;
vec3 envSky(vec3 d,float lod){d.y=max(d.y,.002);d=normalize(d);vec3 c=textureLod(tEnv,hemiE(d),lod).rgb;return c;}
vec3 envAll(vec3 d,float lod){vec3 c=envSky(d,lod);float e=asin(clamp(d.y,-1.,1.));if(e<.75){vec4 m=textureLod(tMnt,vec2(atan(d.z,d.x)/6.2831853+.5,sat((e+.05)/.8)),0.);c=mix(c,m.rgb,m.a);}return c;}
uniform sampler2D tSH;
vec3 skyIrr(vec3 n){vec3 a=texelFetch(tSH,ivec2(0,0),0).rgb,b=texelFetch(tSH,ivec2(1,0),0).rgb,c=texelFetch(tSH,ivec2(2,0),0).rgb,d=texelFetch(tSH,ivec2(3,0),0).rgb;return max(a+b*n.x+c*n.y+d*n.z,vec3(0.));}
vec3 lampAt(vec3 p,vec3 n){vec3 c=vec3(0.);for(int i=0;i<${L.NL};i++){if(uLC[i].w<=0.)continue;vec3 d=uLP[i].xyz-p;float q=dot(d,d);float r=uLP[i].w;if(q>r*r)continue;c+=uLC[i].rgb*uLC[i].w*(sat(dot(n,d)*inversesqrt(q))*.8+.2)*sq(1.-sq(q/(r*r)))/(q+.15);}return c;}
vec3 shadeGround(vec3 p){vec2 e=texture(tNrm,p.xz/640.+.5).xy*2.-1.;e=sign(e)*e*e;vec3 n=normalize(vec3(e.x,sqrt(max(.02,1.-dot(e,e))),e.y));vec3 a=textureLod(tAlb,p.xz/640.+.5,0.).rgb;a*=a;if(p.y<0.)a=mix(a,vec3(.02,.05,.045),sat(-p.y));else a=mix(a*mix(1.,.6,u_wet.x),vec3(.8,.85,.92),u_wet.y*.85);
 return a/PI*(u_sunCol.rgb*sat(dot(n,uL))*textureLod(tSunMap,p.xz/640.+.5,0.).r+skyIrr(n)*.8+lampAt(p,n));}
vec3 litTri(vec3 x,vec3 m,vec4 al,float jit){float sh=dot(m,uL)>0.?terrSun(x)*rtShadow(x+m*.04,uL,jit,60.,1.,10):0.;vec3 ac=al.rgb*mix(1.,.65,u_wet.x);ac=mix(ac,vec3(.8,.85,.92),sat(u_wet.y*1.2)*step(.5,m.y));return ac/PI*(u_sunCol.rgb*sat(dot(m,uL))*sh+skyIrr(m)*.75+lampAt(x,m))+al.rgb*al.a*u_misc.z*6.;}
vec3 turnN(vec4 B,vec3 m,vec3 d){m=normalize(m);m=vec3(B.x*m.x+B.y*m.z,m.y,-B.y*m.x+B.x*m.z);return dot(m,d)>0.?-m:m;}
// marches everything; returns radiance, w = distance to the first solid hit (or -1 for sky)
vec4 rtScene(vec3 o,vec3 d,float jit,float tmax,int maxc,float envLod){vec3 C=vec3(0.);float T=1.;vec2 p=(o.xz+320.)/CELL,v=d.xz/CELL;v+=vec2(equal(v,vec2(0.)))*1e-6;vec2 iv=1./v;float mv=max(abs(v.x),abs(v.y));float t=0.,dist=-1.;vec3 sc=1./vec3(textureSize(tVol,0));vec3 amb=skyIrr(vec3(0.,1.,0.))*.62;vec4 bn;bool bt=boatHit(o,d,tmax,false,bn);
 for(int i=0;i<maxc;i++){vec2 q=p+v*(t+1e-3);if(q.x<0.||q.y<0.||q.x>=float(GN)||q.y>=float(GN))break;ivec2 c=ivec2(q);uvec4 g=texelFetch(tGrid,c,0),h=texelFetch(tGrid,c+ivec2(0,GN),0);float y=o.y+d.y*t;vec2 e=(vec2(c)+step(0.,v)-p)*iv;float t1=max(min(e.x,e.y),t+1e-3);float y1=o.y+d.y*t1;float ra=max(dec(g.a),dec(h.g));
  if(y>ra){if(d.y>=0.)break;}
  int n=int(g.g&31u),sk=int(g.g>>5);float te=min(t1,tmax),lo=min(y,y1);bool solid=false;vec3 sC=vec3(0.);
  if(lo<dec(h.r)){float a=t,dt=(te-t)/6.;for(int k=0;k<6;k++){float b=a+dt;vec3 w=o+d*b;if(w.y<hgt(w.xz)){float m0=a,m1=b;for(int z=0;z<4;z++){float m=(m0+m1)*.5;vec3 x=o+d*m;if(x.y<hgt(x.xz))m1=m;else m0=m;}te=m1;solid=true;sC=vec3(-1.);break;}a=b;}}
  if(n>0&&lo<dec(g.b)){vec4 bh=vec4(0.);int bi=-1;
   for(int k=0;k<n;k++){int id=int(texelFetch(tRef,ivec2((int(g.r)+k)&511,(int(g.r)+k)>>9),0).r);vec4 B=instT(id*2+1);int pr=int(B.z);vec4 P0=instT(pr);if(P0.w>0.)continue;vec4 A=instT(id*2),P1=instT(pr+1);Ray r=toLocal(A,B,o,d);vec2 s=slab(r.o,r.d,P0.xyz,P1.xyz);if(s.y<max(s.x,t)||s.x>te)continue;vec4 hn;if(bvhHit(int(P1.w),r,te,false,hn)){solid=true;bh=hn;bi=id;}}
   if(bi>=0)sC=litTri(o+d*te,turnN(instT(bi*2+1),bh.xyz,d),bvhT(int(bh.w)),jit);
   for(int k=0;k<n&&T>.03;k++){int id=int(texelFetch(tRef,ivec2((int(g.r)+k)&511,(int(g.r)+k)>>9),0).r);vec4 B=instT(id*2+1);int pr=int(B.z);vec4 P0=instT(pr);if(P0.w<=0.)continue;vec4 A=instT(id*2),P1=instT(pr+1);Ray r=toLocal(A,B,o,d);vec2 s=slab(r.o,r.d,P0.xyz,P0.xyz+P1.xyz*P0.w);s=vec2(max(s.x,t),min(s.y,te));float l=s.y-s.x;if(l<=0.)continue;vec4 P2=instT(pr+2),P3=instT(pr+3);float m=clamp(ceil(l*1.9),1.,7.),dt=l/m;vec3 a=((r.o+r.d*(s.x+dt*jit)-P0.xyz)/P0.w+P2.xyz),b=r.d*dt/P0.w;vec3 ld=toLocal(vec4(0.,0.,0.,A.w),B,vec3(0.),uL).d*.9/P0.w;float ts=terrSun(o+d*(s.x+l*.5));vec3 lc=leafSeason(P3.rgb,fract(B.w*3.7),P3.w);
     for(float z=0.;z<m;z++){vec3 x=(a+b*z);vec2 w=textureLod(tVol,x*sc,0.).rg;w*=w;w.x*=4.*mix(1.,u_season.z,P1.w);w.y*=40.;float sg_=w.x+w.y;if(sg_<.02)continue;float al=1.-exp(-sg_*dt);vec2 w2=textureLod(tVol,(x+ld)*sc,1.).rg;w2*=w2;float sh=exp(-(w2.x*4.+w2.y*30.)*2.1);float hy=sat((x.y-P2.y)/P1.y);vec3 cc=mix(lc,vec3(.10,.075,.055),w.y/(sg_+1e-3));cc=mix(cc,vec3(.8,.85,.92),u_wet.y*.5*hy);C+=T*al*cc/PI*(u_sunCol.rgb*(.25+.75*sh)*sh*ts*.75+amb*(.35+.75*hy)+lampAt(o+d*(s.x+dt*z),vec3(0.,1.,0.)));T*=1.-al;if(dist<0.&&T<.5)dist=s.x+dt*z;}}
  }
  if(solid&&T>.02){if(sC.x<0.)sC=shadeGround(o+d*te);C+=T*sC;T=0.;if(dist<0.)dist=te;}
  if(T<.03){T=0.;break;}if(t1>=tmax)break;
  if(n==0&&sk>1&&lo>dec(h.g))t1=max(t1,t+float(sk-1)/mv);t=t1;}
 if(bt&&T>0.){C+=T*litTri(o+d*tmax,turnN(u_boat2,bn.xyz,d),bvhT(int(bn.w)),jit);T=0.;if(dist<0.)dist=tmax;}
 if(T>0.)C+=T*envAll(d,envLod);return vec4(C,dist);}
`;
// terrain horizon: height below which the ground hides the sun
S.horizonF=S.head+S.hgt+`uniform float uSize;in vec2 uv;out vec4 o;void main(){vec2 p=(uv-.5)*uSize;vec2 d=uL.xz;float l=max(length(d),1e-3);d/=l;float tn=max(uL.y,.004)/l;float s=-1e3;float t=uSize<1000.?1.2:9.;for(int i=0;i<56;i++){vec2 q=p+d*t;if(max(abs(q.x),abs(q.y))>2550.)break;s=max(s,hgt(q)-t*tn);t*=uSize<1000.?1.135:1.095;}o=vec4(s);}`;
// sunlight reaching the ground over the whole valley, refreshed a few tiles per frame
S.sunmapF=S.head+S.hgt+S.rt+S.lightmap.replace('tSunMap,','')+`in vec2 uv;out vec4 o;void main(){vec2 p=(uv-.5)*640.;vec3 q=vec3(p.x,hgt(p)+.06,p.y);float s=terrSun(q);if(s>.01)s*=rtShadow(q,uL,.5,200.,1.,40);o=vec4(s);}`;
// half-size pass: sun/moon shadow, traced occlusion, lamp shadow, light shafts
S.shadowF=S.head+S.hgt+S.wpos+S.rt+S.lightmap+`uniform sampler2D tG1,tHist;in vec2 uv;layout(location=0) out vec4 o;layout(location=1) out vec4 o2;
uniform vec4 uQ; // ao rays, shafts steps, shadow distance, history weight
float code(float z){return sat(log2(1.+z)*.0833);}
void main(){float d=texture(tD,uv).r;vec2 px=gl_FragCoord.xy;float r0=ign(px),r1=fract(r0*7.31+hash(px)*.37);vec3 rd=rayAt(uv);bool sky=d>=1.;vec3 p=sky?uCam+rd*400.:wposAt(uv,d);float z=distance(p,uCam);vec4 g=texture(tG1,uv);vec3 n=octD(g.xy);int cls=int(g.w*3.+.4);float sun=1.,ao=1.,lamp=1.;
 vec3 T=normalize(cross(uL,vec3(.31,.02,.95))),B=cross(T,uL);float an=r1*6.2831853,rr=sqrt(r0)*u_sun.w;vec3 ld=normalize(uL+(T*cos(an)+B*sin(an))*rr);
 if(!sky){float nl=dot(n,uL);sun=terrSun(p);bool facing=cls==1||nl>-.02;if(!facing)sun=0.;if(sun>.004&&u_gi.w>.5){
   float far=smoothstep(uQ.z*.75,uQ.z,z);float hg=p.y-hgt(p.xz);
   if(far<1.){float off=cls==1?.10+.22*r1:.03+z*.0012;vec3 o1=p+n*(cls==1?.03:off)+ld*(cls==1&&hg>.9?.32:.02);float s=rtShadow(o1,ld,r1,140.,min(1.5,z*.018),30);sun*=mix(s,1.,far*0.)*(1.-far)+far*mix(textureLod(tSunMap,p.xz/640.+.5,0.).r,.75,smoothstep(.8,3.,hg));}
   else sun*=max(abs(p.x),abs(p.z))<318.?mix(textureLod(tSunMap,p.xz/640.+.5,0.).r,.75,smoothstep(.8,3.,hg)):1.;
   // short screen-space ray picks up blades, petals and leaves that the grid does not hold
   if(sun>.02&&z<26.){float len=.10+z*.022;vec4 a=uVP*vec4(p+n*.012,1.),b=uVP*vec4(p+n*.012+ld*len,1.);vec3 A=a.xyz/a.w*.5+.5,D=(b.xyz/b.w*.5+.5-A)/7.;float occ=0.;for(float i=0.;i<7.;i++){vec3 q=A+D*(i+.35+.65*r0);if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)break;float dz=textureLod(tD,q.xy,0.).r;vec3 w=wposAt(q.xy,dz),w0=wposAt(q.xy,q.z);float gap=distance(w0,uCam)-distance(w,uCam);if(gap>.012+z*.002&&gap<.16+z*.02){occ=1.-i/9.;break;}}sun*=1.-occ*.85*(1.-smoothstep(16.,26.,z));}
  }
  if(uQ.x>0.&&u_gi.w>.5){float a=0.;vec3 t=normalize(abs(n.y)<.9?cross(n,vec3(0.,1.,0.)):cross(n,vec3(1.,0.,0.))),b=cross(n,t);for(float i=0.;i<uQ.x;i++){float e1=fract(r0+i*.618),e2=fract(r1+i*.754);float s=sqrt(e1),ph=e2*6.2831853;vec3 q=normalize(t*cos(ph)*s+b*sin(ph)*s+n*sqrt(1.-e1)+(cls==1?vec3(0.,.35,0.):vec3(0.)));float tm=6.;float k=rtShadow(p+n*(.05+z*.002),q,r1,tm,1.,5);vec3 w=p+q*.9;float gd=hgt(w.xz)-w.y;k*=1.-sat(gd*1.6)*.8;a+=k;}ao=.22+.78*a/uQ.x;ao=mix(ao,1.,smoothstep(60.,110.,z));}
  {int bi=-1;float bw=0.;for(int i=0;i<${L.NL};i++){if(uLC[i].w<=0.)continue;float q=distance(uLP[i].xyz,p);if(q<uLP[i].w){float w=lum(uLC[i].rgb)*uLC[i].w*sq(1.-sq(q/uLP[i].w))/(q*q+.2);if(w>bw){bw=w;bi=i;}}}if(bi>=0&&bw>.003){vec3 e=uLP[bi].xyz+(vec3(r0,r1,fract(r0*3.7))-.5)*.16-p;float l=length(e);lamp=rtShadow(p+n*.05,e/l,r1,l-.32,0.,14);}}
 }
 // shafts: is the air along the view ray lit? follow each sample down the sun ray to the lit-ground map
 float sh=0.;{float L=min(z,110.);float N=uQ.y;for(float i=0.;i<N;i++){float t=L*sq((i+r0)/N);vec3 a=uCam+rd*t;float y=hgt(a.xz);vec2 q=a.xz-uL.xz/max(uL.y,.05)*max(0.,a.y-y);float s=textureLod(tSunMap,q/640.+.5,0.).r;sh+=s*(2.*(i+r0)/N);}sh/=max(N,1.);}
 float dc=code(sky?4000.:z);o=vec4(sun,ao,lamp,dc);
 // haze far away: which stretches of the view lie in the shadow of a mountain?
 float hz=0.;{float L=min(z,2300.);for(float i=0.;i<6.;i++){vec3 a=uCam+rd*(L*(i+.3+.5*r0)/6.);bool co=max(abs(a.x),abs(a.z))<315.;float s=co?textureLod(tTS,a.xz/640.+.5,0.).r:textureLod(tTSo,a.xz/5120.+.5,0.).r;hz+=smoothstep(-22.,22.,a.y-s);}hz/=6.;}
 o2=vec4(sh,hz,0.,1.);
 vec4 pc=uPVP*vec4(p,1.);vec2 h=pc.xy/pc.w*.5+.5;if(uQ.w<1.&&pc.w>0.&&all(greaterThan(h,vec2(0.)))&&all(lessThan(h,vec2(1.)))){vec4 q=texture(tHist,h);float ez=code(pc.w/max(dot(normalize(p-uCam),normalize(vec3(uV[0].z,uV[1].z,uV[2].z)*-1.)),.2));float k=abs(q.a-dc)<.012?uQ.w:1.;o.rgb=mix(q.rgb,o.rgb,k);}
}`;
// probes: a rolling 32x32 field of columns, four heights each, first-order spherical harmonics
S.probeV=S.head+`in vec4 a_q;flat out vec4 vq;void main(){vq=a_q;vec2 t=mod(a_q.xy,32.)+.5;gl_Position=vec4(t/16.-1.,0.,1.);gl_PointSize=1.;}`;
S.probeF=S.head+S.hgtC+S.rt+S.lightmapC+S.rtShade+`uniform float uLayer,uRays;flat in vec4 vq;layout(location=0) out vec4 r;layout(location=1) out vec4 g;layout(location=2) out vec4 b;
void main(){vec2 p=(vq.xy+.5)*5.;float hh=uLayer<.5?.9:uLayer<1.5?3.8:uLayer<2.5?9.5:20.;vec3 o=vec3(p.x,max(hgt(p),0.)+hh,p.y);r=g=b=vec4(0.);float ph=hash(vq.xy+u_sunCol.w*.37)*6.2832;float of=hash(vq.yx+u_sunCol.w*.73+uLayer);
 for(float i=0.;i<uRays;i++){float y=1.-2.*(i+of)/uRays;float s=sqrt(max(0.,1.-y*y)),a=i*2.39996323+ph;vec3 d=vec3(s*cos(a),y,s*sin(a));vec3 c=min(rtScene(o,d,fract(of+i*.618),90.,18,3.5).rgb,vec3(60.));vec4 w=vec4(1.,d*2.);r+=w*c.r;g+=w*c.g;b+=w*c.b;}
 float k=PI/uRays;r*=k;g*=k;b*=k;}`;
S.gi=`uniform sampler3D tGI0,tGI1,tGI2;
vec3 giIrr(vec3 p,vec3 n,float gy){vec2 e=abs(p.xz/5.-u_gi.xy);float f=smoothstep(14.8,12.,max(e.x,e.y))*u_gi.z;vec3 s=skyIrr(n);if(f<=0.)return s;float h=max(p.y-gy,0.);float l=h<.9?0.:h<3.8?(h-.9)/2.9:h<9.5?1.+(h-3.8)/5.7:min(2.+(h-9.5)/10.5,3.);vec3 u=vec3(p.x/160.,(l+.5)/4.,p.z/160.);vec4 q=vec4(1.,n*.9);vec3 c=vec3(dot(textureLod(tGI0,u.xzy,0.),q),dot(textureLod(tGI1,u.xzy,0.),q),dot(textureLod(tGI2,u.xzy,0.),q));return mix(s,max(c,vec3(0.)),f);}
`;
S.shF=S.head+`uniform sampler2D tEnv,tMnt;in vec2 uv;out vec4 o;
void main(){int k=int(gl_FragCoord.x);vec3 s=vec3(0.);for(float i=0.;i<128.;i++){float y=(i+.5)/64.-1.;float r=sqrt(max(0.,1.-y*y)),a=i*2.39996323;vec3 d=vec3(r*cos(a),y,r*sin(a));vec3 c;if(y<0.)c=u_amb.rgb;else{c=textureLod(tEnv,hemiE(d),4.).rgb;float e=asin(y);if(e<.75){vec4 m=textureLod(tMnt,vec2(atan(d.z,d.x)/6.2831853+.5,sat((e+.05)/.8)),0.);c=mix(c,m.rgb,m.a);}}s+=c*(k==0?1.:k==1?d.x*1.8:k==2?d.y*1.8:d.z*1.8);}o=vec4(s*PI/128.,1.);}`;
S.waves=`// the lake does not stand inside the boat
bool inHull(vec2 p){if(u_boat.w<.5)return false;vec2 q=p-u_boat.xz;float a=abs(u_boat2.x*q.x-u_boat2.y*q.y),b=(u_boat2.y*q.x+u_boat2.x*q.y)/1.95;if(abs(b)>.985)return false;return a<.545*(b<0.?1.-.42*pow(-b,3.2):1.-pow(b,2.1));}
vec2 fr8(vec2 p,float fp);
vec3 wave(vec2 p,float dist,float fp){ // lake surface normal; amplitude fades with pixel footprint
 float w=.30+u_wind.z*1.5;vec2 g=vec2(0.);float t=uTime,lost=0.;
 for(int i=0;i<7;i++){float f=float(i);float a=f*2.39+.4;vec2 d=normalize(vec2(cos(a),sin(a))+u_wind.xy*1.1);float k=.42*pow(1.72,f);float am=(f<2.?.020:.040*pow(.86,f-2.))*w;float fade=1.-smoothstep(.6,2.6,k*fp);g+=d*cos(dot(p,d)*k+t*sqrt(9.8*k)*.55+f*1.7+sin(dot(p,d.yx)*k*.31+f)*1.3)*am*fade;lost+=sq(am*(1.-fade));}
 g+=(hash2(gl_FragCoord.xy+u_sunCol.w*7.)+hash2(gl_FragCoord.yx+u_sunCol.w*11.+31.)-1.)*sqrt(lost)*1.1;
 vec2 q=p*.9+u_wind.xy*t*.10;vec2 n1=texture(tNoise,q*.11).ba+texture(tNoise,q*.27-t*.012).ba-1.;n1+=(texture(tNoise,q.yx*.71+t*.021).ba-.5)*.75;g+=n1*(.05+.16*u_wind.z)*(1.-smoothstep(6.,60.,dist))*(.4+.6*w);
 // rings left by oars, ducks, wading feet and jumping fish
 g+=fr8(p,fp);
 return normalize(vec3(-g.x,1.,-g.y));}
vec2 fr8(vec2 p,float fp){vec2 g=vec2(0.);if(u_spare.y>.5)for(int i=0;i<8;i++){vec4 r=uFr[RP0+i];if(r.w<=0.)continue;vec2 e=p-r.xy;float l=length(e),s=.075+.055*r.z,x=(l-.12-r.z*.85)/s;if(abs(x)<3.2)g+=e/max(l,.05)*sin(x*2.4)*exp(-x*x*.45)*r.w*exp(-r.z*.52)*(1.-smoothstep(.4,1.6,fp/s));}return g;}
vec2 rings(vec2 p,float amt){vec2 g=vec2(0.);for(int i=0;i<3;i++){float s=1.6+float(i)*.9;vec2 q=p*s+float(i)*3.7;vec2 c=floor(q);float h=hash(c+float(i)*17.);float t=fract(uTime*(.9+.4*h)+h*7.);vec2 o=(hash2(c+floor(uTime*(.9+.4*h)+h*7.)*1.7)-.5)*.6+.5;vec2 d=q-c-o;float l=length(d);float r=t*.42;float w=smoothstep(.07,0.,abs(l-r))*(1.-t)*step(h,amt);g+=d/max(l,.02)*w*sin((l-r)*60.)*.5;}return g;}
vec3 brookN(vec3 n,vec3 p,float z){vec2 g=fr8(p.xz,z*u_jit.w*2.);if(u_wet.z>.01&&z<30.)g+=-rings(p.xz*1.3,u_wet.z)*.4*(1.-z/30.);return normalize(vec3(n.x-g.x,n.y,n.z-g.y));}
`;
// mirror pass at half size: lake, puddles, stream
S.reflF=S.head+S.hgtC+S.wpos.replace('uniform sampler2D tD;','')+S.rt+S.lightmapC+S.rtShade+`uniform sampler2D tMir;uniform vec4 uQ;in vec2 uv;out vec4 o;
void main(){vec4 m=texture(tMir,uv);if(m.w<.5){o=vec4(0.);return;}vec3 rd=rayAt(uv);vec3 p=uCam+rd*(m.w<1.5?-uCam.y/rd.y:m.z),n=vec3(m.x,sqrt(max(.02,1.-dot(m.xy,m.xy))),m.y);
 vec3 r=reflect(rd,n);if(r.y<.012){r.y=.012+abs(r.y)*.25;r=normalize(r);}vec4 c=u_gi.w>.5?rtScene(p+n*.03,r,ign(gl_FragCoord.xy),420.,int(uQ.x),0.):vec4(envAll(r,0.),-1.);if(c.w>0.)c.rgb=mix(c.rgb,envSky(vec3(r.x,.07,r.z),5.),1.-exp(-c.w*(u_fog.x+.00003+u_fog.w*.25*exp(-max(p.y+r.y*c.w*.5,0.)*.3))));o=vec4(min(c.rgb,vec3(40.)),1.);}`;
}
