// Rasterised geometry: ground, models, billboards, grass.
'use strict';
{const L=window.LV,S=L.S;
S.terrainV=S.head+S.hgt+`in vec2 a_g;in vec4 i_n;out vec3 wp;
void main(){vec2 g=a_g;float r=abs(i_n.w);vec2 p=i_n.xy+g/16.*i_n.z;float h=hgt(p);float k=i_n.w<0.?1.:smoothstep(.78,.98,distance(vec3(p.x,h,p.y),uCam)/r);g-=fract(g*.5)*2.*k;p=i_n.xy+g/16.*i_n.z;wp=vec3(p.x,hgt(p),p.y);gl_Position=uVP*vec4(wp,1.);}`;
// what the ground is made of; also used to bake the coarse ground colour that traced rays see
S.ground=`uniform sampler2D tM0,tM1,tNrm,tNrmO,tNoise;uniform sampler2DArray tGA,tGN;
vec3 grassTint(vec2 p,out float dry){float a=texture(tNoise,p*.0123).r,b=texture(tNoise,p*.071).g;dry=sat((a-.42)*1.5+(b-.5)*.5);vec3 c=mix(vec3(.070,.112,.026),vec3(.170,.162,.060),dry*.75);c=mix(c,vec3(.040,.080,.022),sat((.38-a)*2.2));c=mix(c,vec3(.22,.155,.045),u_season.x*.72);return mix(c,c*vec3(.80,1.18,.75),u_season.w);}
struct Gnd{vec3 alb;vec3 n;float rough,ao,pud;};
void lay(inout vec4 A,inout vec4 N,float w,int l,vec2 uv,vec2 dx,vec2 dy,float bias,inout float W){vec3 a=textureGrad(tGA,vec3(uv,l),dx,dy).rgb;vec3 n=textureGrad(tGN,vec3(uv,l),dx,dy).rgb;float k=w*exp((n.z+bias)*3.5*w);A+=vec4(a,n.z)*k;N.xy+=(n.xy*2.-1.)*k;W+=k;}
Gnd ground(vec3 p,vec3 gn,float dist){Gnd o;vec2 u0=p.xz/640.+.5;vec4 m0=texture(tM0,u0),m1=texture(tM1,u0);bool core=max(abs(p.x),abs(p.z))<319.;float n1=texture(tNoise,p.xz*.043).g,n2=texture(tNoise,p.xz*.31).r;
 float slope=1.-gn.y;float wT,wL,wD,wP,wR;
 if(core){wD=m0.r;wP=m0.g;wR=m0.b;wL=m0.a;wT=max(0.,1.-wD-wP-wR-wL);}
 else{wR=smoothstep(.20,.36,slope+(n1-.5)*.16);wD=0.;wP=smoothstep(.10,.22,slope+(n1-.5)*.1)*(1.-wR)*smoothstep(150.,420.,p.y);wL=(1.-wR)*(1.-wP)*.35*n1;wT=1.-wR-wP-wL;}
 vec2 t=p.xz*mat2(.8,.6,-.6,.8);vec2 dx=dFdx(p.xz),dy=dFdy(p.xz);float det=1.-smoothstep(55.,160.,dist);vec4 A=vec4(0.),N=vec4(0.);float W=1e-4;float dry;vec3 gt=grassTint(p.xz,dry);
 vec2 farN=vec2(0.);
 #define L(w,l,s,b) if(w>.015)lay(A,N,w,l,t*s,dx*s,dy*s,b,W);
 L(wT,0,.62,0.) L(wL,1,.66,0.) L(wD,2,.58,.05) L(wP,3,.80,.1)
 if(wR>.015){vec3 an=pow(abs(gn),vec3(4.));an/=an.x+an.y+an.z;vec3 q=p*.33;vec3 a=vec3(0.),n=vec3(0.);vec3 qx=dFdx(q),qy=dFdy(q);if(an.y>.1){a+=textureGrad(tGA,vec3(q.xz,4),qx.xz,qy.xz).rgb*an.y;n+=textureGrad(tGN,vec3(q.xz,4),qx.xz,qy.xz).rgb*an.y;}if(an.x>.1){a+=textureGrad(tGA,vec3(q.zy,4),qx.zy,qy.zy).rgb*an.x;n+=textureGrad(tGN,vec3(q.zy,4),qx.zy,qy.zy).rgb*an.x;}if(an.z>.1){a+=textureGrad(tGA,vec3(q.xy,4),qx.xy,qy.xy).rgb*an.z;n+=textureGrad(tGN,vec3(q.xy,4),qx.xy,qy.xy).rgb*an.z;}a/=max(an.x*step(.1,an.x)+an.y*step(.1,an.y)+an.z*step(.1,an.z),.3);n/=max(an.x*step(.1,an.x)+an.y*step(.1,an.y)+an.z*step(.1,an.z),.3);float k=wR*exp((n.z+.15)*3.5*wR);A+=vec4(a,n.z)*k;N.xy+=(n.xy*2.-1.)*k*1.2;W+=k;}
 if(wL>.25&&dist>9.){vec2 r=p.xz*mat2(.6,-.8,.8,.6)*.23+.37;float k=wL*smoothstep(9.,30.,dist)*.62;vec3 a=textureGrad(tGA,vec3(r,1.),dx*.23,dy*.23).rgb;A.rgb=mix(A.rgb,a*W,k);} // a second, larger sample hides the repeat
 A/=W;N/=W;vec3 c=A.rgb;float turf=wT/(wT+wL+wD+wP+wR+1e-4);
 float fg=turf*smoothstep(5.,34.,dist);vec3 gc=c*(gt/vec3(.052,.066,.020))*.62;{vec3 fg3=gt*(.74+.36*n2)*mix(vec3(1.),vec3(1.06,.86,1.05),smoothstep(30.,130.,dist));c=mix(c,mix(gc,fg3,smoothstep(10.,60.,dist)),turf);}
 c*=mix(vec3(1.),vec3(.86+.28*n1),.8);c*=mix(vec3(1.),vec3(.78,.81,.88),wD);
 if(core){float fl=m1.r*u_season.y;vec3 fc=mix(vec3(.62,.20,.30),vec3(.75,.62,.60),smoothstep(.45,.6,texture(tNoise,p.xz*.029+.2).r));fc=mix(fc,vec3(.22,.18,.55),smoothstep(.52,.64,texture(tNoise,p.xz*.021+.7).r));c=mix(c,mix(fc,vec3(lum(fc)),.35),fl*.17*smoothstep(18.,75.,dist)*step(.3,turf)*smoothstep(.38,.62,n2+.12));}
 else{vec3 an=abs(gn);vec2 rp=an.x>an.z?p.zy:p.xy;vec3 r1=texture(tGA,vec3(rp*.0105,4.)).rgb,r2=texture(tGA,vec3(rp*.047+.3,4.)).rgb;vec3 rn=texture(tGN,vec3(rp*.0105,4.)).rgb,rn2=texture(tGN,vec3(rp*.047+.3,4.)).rgb;float st=.5+.5*sin(p.y*.085+n1*6.+n2*2.);vec3 rk=vec3(.158,.154,.152)*(r1/.145)*(.55+.45*r2/.145)*mix(.72,1.18,st*.6+.4*rn.z);rk=mix(rk,rk*vec3(1.10,1.0,.89),n1);c=mix(c,rk,wR*smoothstep(60.,220.,dist));farN=((rn.xy*2.-1.)*1.2+(rn2.xy*2.-1.)*.55)*wR*smoothstep(60.,220.,dist);float fr=smoothstep(330.,190.,p.y+60.*(n1-.5))*(1.-smoothstep(.22,.36,slope));vec3 fo=mix(vec3(.020,.045,.018),vec3(.050,.085,.022),n1);fo=mix(fo,vec3(.16,.085,.02),u_season.x*.35*n2);float ff=fr*smoothstep(240.,760.,dist);c=mix(c,fo*(.55+.9*n2),ff*.92);float al=smoothstep(560.,680.,p.y+190.*(n1-.5)-(slope-.18)*420.);c=mix(c,vec3(.80,.84,.90),al*smoothstep(.46,.30,slope));}
 vec3 nn=normalize(vec3(gn.x,gn.y,gn.z));if(dot(farN,farN)>0.){vec3 hx=normalize(vec3(gn.z,0.,-gn.x)+1e-4);nn=normalize(nn+(hx*farN.x+cross(nn,hx)*farN.y)*.62);}vec2 tn=N.xy*mat2(.8,-.6,.6,.8)*det*(wR>.5?1.:.9);vec3 T=normalize(vec3(nn.y,-nn.x,0.)),B=cross(T,nn);nn=normalize(nn+(T*tn.x-B*tn.y)*(1.-.45*turf));
 o.ao=mix(1.,.45+.55*smoothstep(0.,.7,A.a),det*.8);o.rough=.93;o.pud=0.;
 float wet=core?max(m1.b*.55,u_wet.x):u_wet.x;
 #ifdef WATERY
 float wl=smoothstep(.55,.02,p.y)*step(-20.,p.y)*float(core);wet=max(wet,wl);
 {vec2 fq=(p.xz-uW.xy)*uW.zw;if(fq.x>0.&&fq.y>0.&&fq.x<1.&&fq.y<1.){float up=(textureLod(tFlow,fq,0.).w-.5)*1.6;wet=max(wet,smoothstep(.20,.03,up-(n2-.5)*.14));}}
 if(core&&u_wet.w>.01){float flat_=smoothstep(.93,.985,gn.y);float ph=texture(tNoise,p.xz*.085+.13).r*.75+n2*.25;float pl=smoothstep(.56-.10*u_wet.w,.70-.10*u_wet.w,ph+(wD+wP*.3)*.16-A.a*.10)*flat_*u_wet.w*sat(wD*1.6+wL*.5+.12);o.pud=smoothstep(.35,.75,pl)*(1.-smoothstep(28.,60.,dist)*.6);}
 #endif
 c*=mix(1.,.52,wet*.9);o.rough=mix(o.rough,.50,wet*.7);
 float sn=u_wet.y*(1.-roofed(p));if(sn>.001){float up=smoothstep(.62,.86,gn.y);float fw=smoothstep(35.,150.,dist),n3=mix(n2,texture(tNoise,p.xz*.0043+.4).r*.7+texture(tNoise,p.xz*.017+.1).g*.3,fw);float th=.03+.40*sat(n3*.62+n1*.30+(1.-mix(A.a,.5,fw))*.22-.05)+(core?.33*wD+.10*wP-.05*wR:-.22*smoothstep(140.,520.,p.y));th=max(th,.0);float s=smoothstep(th,th+.24,sn)*up*(core?smoothstep(.10,.42,p.y+(n2-.5)*.25):1.);c=mix(c,vec3(.80,.85,.92),s);nn=normalize(mix(nn,gn,s*.75));o.rough=mix(o.rough,.65,s);o.ao=mix(o.ao,1.,s*.7);o.pud*=1.-s;}
 if(o.pud>.001){c=mix(c,c*.45,o.pud);nn=normalize(mix(nn,vec3(0.,1.,0.),o.pud));o.rough=mix(o.rough,.02,smoothstep(.3,.8,o.pud));o.ao=mix(o.ao,1.,o.pud);}
 o.alb=c;o.n=nn;return o;}
vec3 gndN(vec2 p){vec2 e=max(abs(p.x),abs(p.y))<319.?texture(tNrm,p/640.+.5).xy:texture(tNrmO,p/5120.+.5).xy;e=(e*2.-1.);e=sign(e)*e*e;return normalize(vec3(e.x,sqrt(max(.02,1.-dot(e,e))),e.y));}
`;
S.terrainF=S.head+`#define WATERY 1
uniform sampler2D tFlow;uniform vec4 uW;
`+S.ground+S.gout+`in vec3 wp;
void main(){vec3 gn=gndN(wp.xz);Gnd g=ground(wp,gn,distance(wp,uCam));gbuf(g.alb,g.ao,g.n,g.rough,g.pud>.5?2.:0.);}`;
S.groundBakeF=S.head+S.ground+`in vec2 uv;out vec4 o;void main(){vec2 p=(uv-.5)*640.;vec3 q=vec3(p.x,8.,p.y);Gnd g=ground(q,gndN(p),200.);vec4 m0=texture(tM0,uv);o=vec4(sqrt(g.alb),1.);}`;
// models: trees, plants, buildings. mat < 12 tiled surface, 16.. leaf sheet
S.meshAttr=['a_p','a_n','a_t','a_c','i_a','i_b'];
S.meshV=S.head+S.wind+`in vec4 a_p,a_n,a_t,a_c,i_a,i_b;uniform vec4 uC,uRock;uniform float uFlex;out vec3 wp,vn;out vec2 vt;out vec4 vc;flat out vec4 vi;flat out float vm;
void main(){vec3 l=a_p.xyz*uC.w+uC.xyz,ln=a_n.xyz;if(uRock.w>0.){l.y-=uRock.z;float a=uRock.x,b=uRock.y;mat3 Q=mat3(cos(b),sin(b),0.,-sin(b),cos(b),0.,0.,0.,1.)*mat3(1.,0.,0.,0.,cos(a),sin(a),0.,-sin(a),cos(a));l=Q*l;ln=Q*ln;l.y+=uRock.z;}float c=cos(i_b.x),s=sin(i_b.x);mat3 R=mat3(c,0.,-s,0.,1.,0.,s,0.,c);vec3 p=R*l*i_a.w+i_a.xyz;vn=R*ln;if(uFlex>0.)p+=sway(p,max(0.,l.y*i_a.w),uFlex,a_n.w,i_b.y);wp=p;vt=a_t.xy/1024.;vc=vec4(a_c.rgb*1.6,a_p.w);vm=floor(a_c.a*255.+.5);vi=vec4(i_b.yzw,i_a.w);gl_Position=uVP*vec4(p,1.);}`;
S.season=`vec3 leafSeason(vec3 c,float r,float tile){if(u_season.w<-.5)return c; // painting billboards: they get their season later
 c=mix(vec3(lum(c)),c,tile>4.5&&tile<5.5?1.:.74)*vec3(1.10,.97,1.0); // tile: leaf sheet index
 float ever=step(5.5,tile)*step(tile,7.5);float bl=step(4.5,tile)*step(tile,5.5);float l=lum(c);float au=u_season.x*(1.-ever);
 float q=fract(r*5.+tile*.37);vec3 a=mix(vec3(.60,.42,.085),vec3(.54,.245,.055),smoothstep(.25,.55,q));a=mix(a,vec3(.42,.105,.040),smoothstep(.66,.82,q));a=mix(a,vec3(.36,.225,.105),smoothstep(.88,.97,q));if(tile<1.5)a=mix(a,vec3(.56,.13,.035),.45);if(tile>2.5&&tile<4.5)a=mix(vec3(.66,.49,.10),vec3(.50,.40,.12),q);if(tile>8.5&&tile<9.5)a=mix(vec3(.30,.165,.062),vec3(.40,.265,.095),q);
 c=mix(c,a*l*6.2,au*(1.-bl)*mix(.72,.97,smoothstep(.0,.35,fract(r*11.3))));
 if(bl>.5)c=mix(mix(vec3(.062,.108,.026)*(l*1.5+.25),vec3(.40,.155,.04)*(l*1.3+.1),u_season.x),c,smoothstep(.12,.42,u_season.w));return mix(c,c*vec3(.92,1.22,.70),u_season.w*(1.-ever)*(1.-bl));}
`;
// real leaves on real shoots: each card of the crowns near the eye gives way to the shoot it is a picture of
S.twigAttr=['a_p','a_n','a_t','a_c','j0','j1','j2','j3','j4','j5'];
S.twigV=S.head+S.wind+`in vec4 a_p,a_n,a_t,a_c,j0,j1,j2,j3,j4,j5;out vec3 wp,vn;out vec2 vt;out vec4 vc;flat out vec4 vi;flat out float vm;
void main(){vec3 q=a_p.xyz*2.;float rnd=a_p.w,ly=floor(a_n.w*127.+.5);float s=j0.w,w=abs(j1.w),fl=sign(j1.w),fold=j2.w,curl=j4.w;vec3 d=j1.xyz,f=j2.xyz,x=cross(d,f)*fl;float v=max(q.y,0.);
 vec3 d2=normalize(d-vec3(0.,curl*v,0.)),f2=normalize(f-d2*dot(f,d2));vec3 p=j0.xyz+x*q.x*w+(d*q.y-vec3(0.,curl*v*v*.5,0.))*s+f2*(q.z*1.35*min(s,w)-abs(q.x)*fold*w);
 vec3 nl=a_n.xyz;vn=x*nl.x+d2*nl.y+f2*nl.z;float h=max(0.,j5.x+p.y-j0.y);p+=sway(p,h,1.,j5.y+.65*(v*.75+.25)*j5.z,j5.w);
 float fr=fract(rnd*7.31+j5.w*3.7);vi=vec4(mix(fract(j5.w*3.7),rnd,.62),1.,0.,1.);vt=a_t.xy;vc=vec4(a_c.rgb*1.6*j3.rgb,j3.w*mix(.50,1.,smoothstep(-.03,.13,q.z))*mix(.72,1.,sat(v*1.4)));vm=64.+ly;wp=p;bool ever=ly>8.5;
 gl_Position=!ever&&fract(rnd*5.17+.3)>u_season.z?vec4(2.,2.,2.,1.):uVP*vec4(p,1.);}`;
S.meshF=S.head+S.season+S.gout+S.hgt+`uniform sampler2D tFlow;uniform vec4 uW;
uniform sampler2DArray tGA,tGN,tPA,tPN,tLA,tLN;uniform sampler2D tFA,tFN,tNoise,tSign;uniform vec2 uTw;in vec3 wp,vn;in vec2 vt;in vec4 vc;flat in vec4 vi;flat in float vm;
vec3 bump(vec3 n,vec2 t,vec3 dx,vec3 dy,vec2 ux,vec2 uy){vec3 a=cross(dy,n),b=cross(n,dx);vec3 T=a*ux.x+b*uy.x,B=a*ux.y+b*uy.y;float m=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));return normalize(n+(T*t.x+B*t.y)*m);}
void main(){vec2 WS=u_wet.xy*(1.-roofed(wp));float f=vi.y;if(f<1.){float d=ign(gl_FragCoord.xy);if(f>=0.?d>f:d<1.+f)discard;}
 vec3 dx=dFdx(wp),dy=dFdy(wp);vec2 ux=dFdx(vt),uy=dFdy(vt);vec3 n=normalize(vn);vec3 c=vc.rgb;float ao=vc.a,r=.85,cls=0.;
 if(uTw.x>0.&&uTw.y*(uTw.x-1.+ign(gl_FragCoord.xy+29.)-distance(wp,uCam))>0.&&vm>15.5&&(uTw.y<0.||vm<31.5))discard;
 if((vm>15.5&&vm<31.5||vm>74.5&&vm<75.5)&&distance(wp,uCam)<.20+.14*ign(gl_FragCoord.xy+11.))discard;
 if(vm>15.5&&vm<31.5){float k=vm-16.;vec2 b=vec2(mod(k,4.),floor(k/4.));vec2 q=(b+vec2(.004+.992*clamp(vt.x,0.,1.),.996-.992*clamp(vt.y,0.,1.)))/vec2(4.,3.);vec4 s=texture(tFN,q,-.6);float a=s.z;float w=max(fwidth(a),.02);
  float la=u_season.z;float ever=step(5.5,k)*step(k,7.5);if(la<.999&&ever<.5&&(k<8.5||k>10.5)){vec2 cell=floor(vt*7.)+vi.x*71.+floor(wp.xz*.7);if(hash(cell+floor(wp.y*1.3))>la)discard;}
  if((a-.42)/w+.5<ign(gl_FragCoord.xy+17.)*.9+.05)discard;
  vec3 t=texture(tFA,q,-.4).rgb;c*=leafSeason(t,fract(vi.x*3.7+.13*floor(vt.x*3.)),k);n=normalize(n+bump(n,(s.xy*2.-1.)*vec2(1.,1.)*.75,dx,dy,ux,uy)*.9);r=k>5.5&&k<7.5?.62:.52;cls=1.;
  if(WS.y>.01){float sn=smoothstep(1.34-WS.y*.80,1.60-WS.y*.80,n.y*.7+.35+.3*texture(tNoise,wp.xz*.7+wp.y*.31).g)*sat(WS.y*7.);c=mix(c,vec3(.80,.85,.92),sn*.88);r=mix(r,.8,sn);}
  c*=mix(1.,.72,WS.x*.7);r=mix(r,.38,WS.x*.7);
 }else if(vm>63.5){float k=vm-64.;bool nd=k>8.5&&k<10.5;vec3 s=nd?texture(tLN,vec3(vt,k),-1.2).rgb:texture(tLN,vec3(vt,k)).rgb;bool wd=k>10.5&&k<11.5,sm=k>11.5;
  float nr=distance(wp,uCam),ct=mix(1.03,.5,smoothstep(0.,.16,nr-.20-.16*fract(vi.x*17.)));if(!wd&&(s.z-ct)/max(fwidth(s.z),.004)+.5<ign(gl_FragCoord.xy+17.)*.8+.1)discard; // a leaf in your face shrinks away whole
  vec3 V=normalize(uCam-wp);if(dot(n,V)<0.)n=-n;vec3 t=texture(tLA,vec3(vt,k)).rgb;float tile=k<.5?0.:k<1.5?2.:k<2.5?3.:k<3.5?8.:k<4.5?4.:k<5.5?1.:k<6.5?11.:k<7.5?9.:k<8.5?5.:6.;if(sm)t*=1.6;else if(!wd)t=leafSeason(t,vi.x,tile);
  if(!wd&&k<8.5&&u_season.x>.01){float ed=1.-smoothstep(.55,1.,s.z+.45*(1.-vt.y));t=mix(t,t*vec3(.80,.55,.42),u_season.x*.55*smoothstep(.35,.9,texture(tNoise,vt*.35+vi.x*7.).r+.25*abs(vt.x-.5)+.2*fract(vi.x*13.)));}
  c*=t;n=bump(n,(s.xy*2.-1.)*.8,dx,dy,ux,uy);r=wd?.82:k>8.5?.55:.40;cls=wd?0.:1.;if(nd)r=.60;if(k>12.5&&k<13.5)r=.46;if(k>11.5&&k<12.5)r=.26;
  if(WS.y>.01){float sn=smoothstep(1.34-WS.y*.80,1.60-WS.y*.80,abs(n.y)*.7+.35+.3*texture(tNoise,wp.xz*.7+wp.y*.31).g)*sat(WS.y*7.);c=mix(c,vec3(.80,.85,.92),sn*.88);r=mix(r,.8,sn);}
  c*=mix(1.,.72,WS.x*.7);if(!wd)r=mix(r,.34,WS.x*.7);
 }else if(vm>59.5&&vm<60.5){float h=hash(floor(wp.xz*23.)+3.);if(max(WS.y*1.6,1.-smoothstep(.05,.5,u_season.z))>h*.85+.05)discard;r=.55;c*=mix(1.,.78,WS.x);cls=1.;}
 else if(vm<11.5||vm>31.5){bool sm=vm>47.5;float ly=sm?vm-48.:vm>31.5?vm-20.:vm;vec3 a,s;float zz=distance(wp,uCam);if(sm){a=texture(tPA,vec3(vt,ly)).rgb;s=texture(tPN,vec3(vt,ly)).rgb;}else{a=texture(tGA,vec3(vt,ly)).rgb;s=texture(tGN,vec3(vt,ly)).rgb;}vec2 tn=s.xy*2.-1.;
  if(zz<2.6&&!sm){float nr=1.-smoothstep(1.,2.6,zz);vec2 u2=vt*vec2(3.7,3.1)+.31;vec3 a2=texture(tGA,vec3(u2,ly)).rgb,s2=texture(tGN,vec3(u2,ly)).rgb;tn+=(s2.xy*2.-1.)*.5*nr;a*=mix(1.,clamp(lum(a2)/max(lum(textureLod(tGA,vec3(u2,ly),6.).rgb),.01),.4,1.7),.38*nr);}
  c*=a;n=bump(n,tn,dx,dy,ux,uy);ao*=mix(.62,1.,smoothstep(0.,.55,s.z));
  r=vm<3.5?.9:vm<8.5?.88:vm<9.5?.80:vm<11.5?.86:vm<32.5?.46:vm<33.5?.62:vm<34.5?.36:vm<35.5?.90:vm<48.5?.90:vm<49.5?.95:vm<50.5?.42:vm<51.5?.17:vm<52.5?.50:vm<53.5?.88:vm<54.5?.90:vm<55.5?.46:vm<56.5?.93:.80;r=clamp(r+.16*(.55-s.z),.05,1.);
  float lv=0.;if(vm==4.||vm==11.){vec2 fq=(wp.xz-uW.xy)*uW.zw;if(fq.x>0.&&fq.y>0.&&fq.x<1.&&fq.y<1.){float fw=textureLod(tFlow,fq,0.).w;if(fw<.96)lv=hgt(wp.xz)-(fw-.5)*1.6;}}
  if(vm==4.){float q=smoothstep(.50,.72,n.y*.62+.42*texture(tNoise,wp.xz*.27+wp.y*.13).r+.22*texture(tNoise,wp.zx*1.3).g-.05)*smoothstep(.0,.34,wp.y-lv)*smoothstep(.52,.80,vc.r);if(q>.01){vec3 mo=texture(tGA,vec3(wp.xz*.9,5.)).rgb;c=mix(c,mo*vec3(1.15,1.05,.9)*(1.-.25*u_season.x),q*.92);r=mix(r,.95,q);}}
  if(vm==4.||vm==11.){float wb=smoothstep(.16,.02,wp.y-lv-.10*texture(tNoise,wp.xz*.9).r)*step(lv-1.5,wp.y);c*=mix(1.,.50,wb);r=mix(r,.38,wb*.8);}
  float por=.60;c*=mix(1.,por,WS.x*sat(n.y*.6+.55));r=mix(r,.35,WS.x*.75*sat(n.y+.4));
  if(WS.y>.01){float sn=smoothstep(1.20-WS.y*.90,1.40-WS.y*.90,n.y*.95+.26*texture(tNoise,wp.xz*.5+wp.y*.2).g)*sat(WS.y*7.);c=mix(c,vec3(.80,.85,.92),sn);r=mix(r,.7,sn);ao=mix(ao,1.,sn*.5);}
 }else if(vm==13.){float on=u_misc.z*(1.-roofed(uCam));if(ign(gl_FragCoord.xy+5.)>mix(mix(.13,.30,on),.96,smoothstep(16.,42.,distance(wp,uCam))))discard;c=on>.01?c*.8:vec3(.03,.04,.045);r=on>.01?on*.55:.06;cls=on>.01?3.:0.;ao=1.;}
 else if(vm==14.){float on=ao<.5?1.:u_misc.z;cls=on>.01?3.:0.;c=mix(c*.35,c,on);r=on;}
 else if(vm==15.){vec3 a=texture(tGA,vec3(vt.y*.21+floor(vt.y)*.3,vt.x*1.1,9.)).rgb;float k=floor(vt.y);float t=texture(tSign,vec2(vt.x,(k+1.-(vt.y-k))/9.)).r;c*=mix(a*1.25,vec3(.045,.035,.03),t);r=.75;}
 else{r=.6;c*=mix(1.,.75,WS.x);if(WS.y>.01){float sn=smoothstep(1.02-WS.y*.62,1.22-WS.y*.62,n.y)*sat(WS.y*7.);c=mix(c,vec3(.80,.85,.92),sn);}cls=vi.z>.5?1.:0.;}
 gbuf(c,ao,n,r,cls);}`;
// far trees: eight painted views around each kind, blended by dither
S.impV=S.head+S.wind+`in vec4 i_a,i_b;uniform vec4 uK[32];out vec2 q0,q1;out vec3 wp;flat out vec4 vi;flat out float mixv;flat out vec3 fc;out vec2 ve;
void main(){int k=int(i_b.w+.5);vec4 A=uK[k*2],B=uK[k*2+1];vec2 e=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));vec3 d=uCam-i_a.xyz;d.y=0.;d=normalize(d);vec3 r=vec3(d.z,0.,-d.x);float w=B.x*i_a.w;vec3 p=i_a.xyz+r*(e.x-.5)*2.*w+vec3(0.,(B.y+e.y*(B.z-B.y))*i_a.w,0.);p+=sway(p,max(0.,(B.y+e.y*(B.z-B.y))*i_a.w),1.,0.,i_b.y);
 float az=atan(d.x,d.z)-i_b.x;float a=fract(az/6.2831853)*8.;float a0=floor(a);mixv=a-a0;q0=(A.xy+vec2(a0+e.x,1.-e.y)*A.zw);q1=(A.xy+vec2(mod(a0+1.,8.)+e.x,1.-e.y)*A.zw);wp=p;fc=d;ve=vec2(e.x*2.-1.,e.y);vi=i_b;gl_Position=uVP*vec4(p,1.);}`;
S.impF=S.head+S.season+S.gout+`uniform sampler2D tIA,tIN,tNoise;in vec2 q0,q1;in vec3 wp;flat in vec4 vi;flat in float mixv;flat in vec3 fc;in vec2 ve;
void main(){float d=ign(gl_FragCoord.xy);float f=vi.z;if(f<1.&&(f>=0.?d>f:d<1.+f))discard;vec2 q=fract(d*7.13+.31)<mixv?q1:q0;vec3 s=texture(tIN,q).rgb;float w=max(fwidth(s.z),.05);if((s.z-.40)/w+.5<d)discard;vec3 c=toLin(texture(tIA,q).rgb);
 float k=vi.w;float tile=k<.5?2.:k<1.5?0.:k<2.5?11.:k<4.5?3.:k<5.5?5.:k<6.5?4.:k<9.5?6.:k<10.5?7.:8.;float wood=step(c.g,c.r*1.02)*(1.-step(4.5,k)*step(k,5.5));vec3 c2=leafSeason(c,fract(vi.y*3.7),tile);c=mix(c2,c,wood*.7);if(u_season.z<.999&&!(tile>5.5&&tile<7.5)&&wood<.5&&hash(floor(q*620.))>u_season.z)discard;
 float dz=distance(wp,uCam);c*=(.86+.30*vi.y)*mix(1.,.78,smoothstep(90.,300.,dz));vec3 n=octD(s.xy);float a=vi.x;float cc=cos(a),ss=sin(a);n=vec3(cc*n.x+ss*n.z,n.y,-ss*n.x+cc*n.z);
 // the crown is round: its flanks turn away from the eye, its skirt looks down
 vec3 rt=vec3(fc.z,0.,-fc.x),nb=normalize(rt*ve.x*.95+vec3(0.,(ve.y-.46)*1.7,0.)+fc*sqrt(max(.08,1.-ve.x*ve.x*.8)));n=normalize(mix(n,nb,wood>.5?.15:.52));float skirt=mix(.62,1.,smoothstep(.12,.62,ve.y));c*=mix(1.,skirt,1.-wood);c*=mix(1.,.75,u_wet.x*.7);if(u_wet.y>.01){float sn=smoothstep(1.40-u_wet.y*.74,1.66-u_wet.y*.74,n.y*.7+.4+.3*texture(tNoise,q*23.).g)*sat(u_wet.y*7.);c=mix(c,vec3(.80,.85,.92),sn*.85);}gbuf(c,mix(.55,.86,smoothstep(.1,.8,ve.y)),n,.7,1.);}`;
// grass: a patch of blades per instance, shaped entirely in the vertex shader
S.grassV=S.head+S.hgt+S.wind+`uniform sampler2D tM0,tM1,tNrm;in vec4 a_b;in vec4 a_v;in vec2 i_c;uniform vec4 uG;uniform vec4 uG2;out vec3 vn,vcol;out float vt,vr;
vec3 gT(vec2 p,out float dry){float a=textureLod(tNoise,p*.0123,0.).r,b=textureLod(tNoise,p*.071,0.).g;dry=sat((a-.42)*1.5+(b-.5)*.5);vec3 c=mix(vec3(.070,.112,.026),vec3(.170,.162,.060),dry*.75);c=mix(c,vec3(.040,.080,.022),sat((.38-a)*2.2));c=mix(c,vec3(.22,.155,.045),u_season.x*.72);return mix(c,c*vec3(.80,1.18,.75),u_season.w);}
void main(){ // uG: cell size, inner radius, outer radius, width ; uG2: height, density
 float h0=hash(i_c*.731+3.1);vec2 q=a_b.xy;if(h0>.5)q=q.yx;if(fract(h0*7.)>.5)q.x=1.-q.x;if(fract(h0*13.)>.5)q.y=1.-q.y;vec2 p=i_c+q*uG.x;float d=distance(p,uCam.xz);float fade=smoothstep(uG.z,uG.z*.80,d)*smoothstep(uG.y*.86,uG.y*1.06+.001,d+.0005);
 vec2 u=p/640.+.5;vec4 m0=textureLod(tM0,u,0.),m1=textureLod(tM1,u,0.);float r=fract(a_b.z*17.31+h0),r2=fract(a_b.w*9.7+h0*3.);float den=m1.g*(1.-m1.a*.3);float big=textureLod(tNoise,p*.017+.4,0.).r;float clump=textureLod(tNoise,p*.23,0.).g;
 float keep=step(r2*uG2.y,den*1.05-.12+.0*clump)*step(fract(a_b.z*5.),uG2.y*1.);float y=hgt(p);if(y<.12)keep=0.;float H=uG2.x*(.40+.70*r)*(.50+.85*sq(clump))*(.60+.8*sat(big*1.6-.35))*mix(.42,1.,smoothstep(.2,.95,den))*(1.+.35*m1.r)*(1.-.35*u_wet.y);H*=fade*keep;
 float dry;vec3 c=gT(p,dry);float t=a_v.x,sd=a_v.y;float a=a_b.w*6.2832+h0*6.;vec2 dir=vec2(cos(a),sin(a));float g=gust(p),s=u_wind.z;float bend=.28+.55*r2+u_wet.x*.12+.25*u_wet.y;vec2 wd=u_wind.xy*(s*(g*1.7-.1)+.12*s*sin(uTime*2.7+p.x*.9+p.y*.7+r*6.))*1.35;
 // trodden path edges and the walker push blades aside
 vec2 pc=p-uCam.xz;float pd=length(pc);wd+=pc/max(pd,.2)*.8*smoothstep(.75,.2,pd);
 vec2 lean=dir*bend+wd;float t2=t*t;vec3 o=vec3(lean.x*t2*H,H*t*(1.-.32*min(dot(lean,lean),1.6)*t),lean.y*t2*H);vec2 side=vec2(-dir.y,dir.x);vec3 view=normalize(vec3(p.x,y,p.y)-uCam);side=normalize(mix(side,vec2(-view.z,view.x)*sign(dot(side,vec2(-view.z,view.x))+1e-4),.45));float w=uG.w*(.7+.6*r)*(1.-t*t*.92)*step(.001,H);
 vec3 wp=vec3(p.x,y-.015,p.y)+o+vec3(side.x,0.,side.y)*sd*w;vec2 e=textureLod(tNrm,u,0.).xy*2.-1.;e=sign(e)*e*e;vec3 gn=normalize(vec3(e.x,1.,e.y));vec3 fd=normalize(vec3(lean.x*2.*t,1.,lean.y*2.*t));vec3 bn=normalize(cross(vec3(side.x,0.,side.y),fd));if(dot(bn,view)>0.)bn=-bn;vn=normalize(mix(gn,bn+vec3(side.x,0.,side.y)*sd*.6,.38)+vec3(0.,.35,0.));
 float seed=step(.93,fract(a_b.z*31.));c=mix(c,vec3(.30,.25,.11),seed*.7+.25*dry*r);c*=mix(.42,1.30,t)*(.80+.4*r);c=mix(c,vec3(.80,.85,.92),sat(u_wet.y*7.)*smoothstep(1.22-1.16*u_wet.y,1.52-1.16*u_wet.y,t+r*.38));vcol=c*mix(1.,.78,u_wet.x*.6);vt=t;vr=mix(.62,.48,u_wet.x*.8);if(H<.004){gl_Position=vec4(2.,2.,2.,1.);return;}gl_Position=uVP*vec4(wp,1.);}`;
S.grassF=S.head+S.gout+`in vec3 vn,vcol;in float vt,vr;void main(){gbuf(vcol,mix(.38,1.,sat(vt*1.5)),normalize(vn),vr,1.);}`;
}
