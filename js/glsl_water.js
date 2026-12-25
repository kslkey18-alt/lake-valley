// Running water: the brook, the pool and the fall. Level, current and foam come from the settled run in data/water.json.
'use strict';
{const L=window.LV,S=L.S;
S.flow=`uniform sampler2D tFlow;uniform vec4 uW; // corner of the grid, one over its size
vec4 flowAt(vec2 p){vec4 f=textureLod(tFlow,(p-uW.xy)*uW.zw,0.);vec2 v=f.xy*2.-1.;return vec4(sign(v)*v*v*4.,f.zw);}
`;
S.brookV=S.head+S.flow+`uniform sampler2D tNoise;in vec3 a_p;in vec2 a_n;out vec3 wp;out vec2 sl;
void main(){vec4 f=flowAt(a_p.xz);float sp=length(f.xy);wp=a_p;sl=a_n;float amp=min(.006+sp*.030+f.z*.055,.10)*(1.-smoothstep(.44,.52,f.w));
 float T=1.3,k=uTime/T,a=fract(k),b=fract(k+.5);vec2 q=a_p.xz;float h=mix(textureLod(tNoise,(q-f.xy*(b-.5)*T)*.21+.4,0.).b,textureLod(tNoise,(q-f.xy*(a-.5)*T)*.21,0.).b,1.-abs(2.*a-1.));wp.y+=(h-.5)*2.4*amp;gl_Position=uVP*vec4(wp,1.);}`;
S.brookF=S.head+S.flow+`uniform sampler2D tNoise;in vec3 wp;in vec2 sl;layout(location=0) out vec4 o;
void main(){vec4 f=flowAt(wp.xz);float sp=length(f.xy),dz=distance(wp,uCam);
 // two copies of every ripple ride the current in turn, so nothing ever stretches out of shape
 float T=1.05,k=uTime/T+textureLod(tNoise,wp.xz*.06,0.).r,a=fract(k),b=fract(k+.5),w=1.-abs(2.*a-1.);vec2 q0=wp.xz-f.xy*(a-.5)*T+floor(k)*.137,q1=wp.xz-f.xy*(b-.5)*T+floor(k+.5)*.137+.5;
 vec2 e=vec2(0.);
 #define N2(s,g) e+=(mix(texture(tNoise,q1*s).ba,texture(tNoise,q0*s).ba,w)-.5)*g;
 N2(.17,1.) N2(.47,.8) N2(1.31,.55)
 float calm=.085+.14*u_wind.z;e*=calm+min(sp,2.4)*.46+f.z*.55;
 // along a fast current the surface stands in short waves across it
 vec2 d=f.xy/max(sp,.05);float st=sin(dot(wp.xz,d)*9.+texture(tNoise,wp.xz*.35).g*9.-uTime*1.7)*smoothstep(.5,1.6,sp);e+=d*st*.16;
 vec3 n=normalize(vec3(-sl.x*.8-e.x,1.,-sl.y*.8-e.y));
 float r1=mix(texture(tNoise,q1*.62).r,texture(tNoise,q0*.62).r,w),r2=mix(texture(tNoise,q1*2.3+.3).g,texture(tNoise,q0*2.3+.3).g,w),r3=mix(texture(tNoise,q1*6.1).r,texture(tNoise,q0*6.1).r,w);
 float pat=r1*.46+r2*.34+r3*.20,F=f.z;float lace=1.-smoothstep(.0,.07,abs(r1*.62+r2*.38-.5)-.012*F);
 float fo=smoothstep(.80-.42*F,.96-.30*F,pat+.05*F);fo=max(fo,lace*smoothstep(.10,.42,F)*(.35+.5*r3));
 // a thin bright edge where water pushes against stone and shingle
 float rim=smoothstep(.455,.492,f.w)*(1.-smoothstep(.497,.512,f.w));fo=max(fo,rim*smoothstep(.12,.9,sp)*smoothstep(.40,.62,r2*.6+r3*.4)*.7);
 fo=max(fo,.46*smoothstep(.22,.85,F)*(.55+.75*r3)); // churned water is full of fine bubbles: milky between the foam, not black
 o=vec4(n.xz,clamp(fo,0.,1.),dz);}`;
// water leaving the lip: position by place along the lip and time since it let go
S.fallp=`uniform sampler2D tFall;uniform vec4 uP,uP2; // uP: middle of the fall, step in time; uP2: size of the table, pool level
vec4 fallAt(float u,float t){vec4 a=textureLod(tFall,vec2((u*(uP2.x-1.)+.5)/uP2.x,(t/uP.w+.5)/uP2.y),0.);return vec4(a.xyz+uP.xyz,a.w);}
`;
S.fallshF=S.head+S.hgt+S.rt+S.lightmap.replace('tSunMap,','')+S.fallp+`in vec2 uv;out vec4 o;void main(){vec3 p=fallAt(uv.x,uv.y*(uP2.y-1.)*uP.w).xyz+vec3(-.42,0.,.907)*.5;p.y=max(p.y,uP2.z+.1);float s=terrSun(p);if(s>.01)s*=rtShadow(p,uL,.5,160.,1.,40);o=vec4(s);}`;
S.fallV=S.head+S.fallp+`uniform sampler2D tNoise;uniform vec4 uK;in vec2 a_g;out vec2 q;out vec4 c;out vec3 wp;flat out float ly;
void main(){float l=float(gl_InstanceID);ly=l;float t=a_g.y*(uP2.y-1.)*uP.w*.98,u=a_g.x;vec4 P=fallAt(u,t),A=fallAt(max(u-.12,0.),t),B=fallAt(min(u+.12,1.),t);vec3 sd=normalize(B.xyz-A.xyz+vec3(.0091,0.,.0042));float s=uTime-t;
 float g=textureLod(tNoise,vec2(u*.35+l*.37,s*.23+l*.21),0.).r-.5,g2=textureLod(tNoise,vec2(u*.9+l*.17,s*.61),0.).g-.5;float r=t*t;
 wp=P.xyz+sd*((u-.5)*(.10+.30*l)*t+g*.55*r+g2*.16*t)+vec3(-.42,0.,.907)*((l-1.)*.16*min(t*2.,1.)+(g2*.45+g*.35)*r*.55)+vec3(u_wind.x,0.,u_wind.y)*u_wind.z*r*.10;
 q=vec2(u,t);c=vec4(P.w,smoothstep(uP2.z-.15,uP2.z+.25,wp.y),smoothstep(1.7,.85,distance(A.xyz,B.xyz)),1.);wp.y=max(wp.y,uP2.z-.1);gl_Position=uVP*vec4(wp,1.);}`;
S.fallF=S.head+S.fallp+`uniform sampler2D tNoise,tD,tSH,tFSh;in vec2 q;in vec4 c;in vec3 wp;flat in float ly;out vec4 o;float lin(float d){return .08*7000./(7000.-d*6999.92);}
void main(){float dz=lin(texelFetch(tD,ivec2(gl_FragCoord.xy),0).r)-lin(gl_FragCoord.z);if(dz<0.)discard;float t=q.y,u=q.x,s=uTime-t;
 float n1=texture(tNoise,vec2(u*1.05+ly*.31,s*.85+ly*.17)).r,n2=texture(tNoise,vec2(u*3.1+ly*.13,s*2.1+.3)).g,n3=texture(tNoise,vec2(u*8.3,s*4.7+ly*.4)).r;float n4=texture(tNoise,vec2(u*21.+ly*.7,s*6.1+n2*.2)).g;float n=n1*.38+n2*.30+n3*.19+n4*.13;
 float ed=smoothstep(0.,.10+.10*t,u)*smoothstep(1.,.90-.10*t,u);float thin=smoothstep(.15,1.7,t);float th=mix(.30,.555,thin)+.16*(1.-ed)+.035*ly;float a=smoothstep(th-.07,th+mix(.30,.10,thin),n)*ed;
 float glass=1.-smoothstep(.05,.42,t);a*=smoothstep(.02,.20,t+(n-.5)*.16);a*=mix(.80,.30,glass)*c.y*c.z*sat(dz*2.5+.15);
 vec3 E=texelFetch(tSH,ivec2(0,0),0).rgb+texelFetch(tSH,ivec2(2,0),0).rgb*.25;float sh=texture(tFSh,vec2(u,t/((uP2.y-1.)*uP.w))).r;vec3 v=normalize(wp-uCam);float cs=dot(v,uL);float ph=.34+.95*pow(sat(cs*.5+.5),6.);
 vec3 w=mix(vec3(.55,.70,.72),vec3(.93,.96,.97),smoothstep(.0,.9,t+c.x))*(.72+.42*smoothstep(.35,.7,n));vec3 col=w*(E*(.62+.25*n)+u_sunCol.rgb*sh*ph)/PI;o=vec4(col*a,a);}`;
S.mirF=S.head+S.hgt+S.wpos+`uniform sampler2D tG1,tW,tNoise;in vec2 uv;out vec4 o;`+S.waves+`
// where the picture is a mirror: lake, brook, puddles. normal, distance, kind
void main(){float d=texture(tD,uv).r;vec3 rd=rayAt(uv);float z=d>=1.?1e4:distance(wposAt(uv,d),uCam);float tw=rd.y<-1e-4?-uCam.y/rd.y:1e9;vec4 b=texture(tW,uv);o=vec4(0.);bool br=b.a>.01&&b.a<z+.05;
 if(uCam.y>0.&&tw<z&&tw<700.&&!(br&&b.a<tw)){vec3 p=uCam+rd*tw;if(max(abs(p.x),abs(p.z))<200.&&hgt(p.xz)<0.&&!inHull(p.xz)){float fp=tw*u_jit.w*2./max(-rd.y,.03);vec3 n=wave(p.xz,tw,fp);if(u_wet.z>.01&&tw<45.)n=normalize(n+vec3(rings(p.xz,u_wet.z),0.).xzy*.5*(1.-tw/45.));o=vec4(n.xz,tw,1.);return;}}
 if(br){vec3 p=uCam+rd*b.a,n=vec3(b.x,sqrt(max(.05,1.-dot(b.xy,b.xy))),b.y);n=brookN(n,p,b.a);o=vec4(n.xz,b.a,2.);return;}
 if(d<1.){vec4 g=texture(tG1,uv);if(int(g.w*3.+.4)==2){vec3 p=uCam+rd*z,n=octD(g.xy);if(g.z<.05&&u_wet.z>.01&&z<22.)n=normalize(n+vec3(rings(p.xz*1.6,u_wet.z),0.).xzy*.35);o=vec4(n.xz,z,3.);}}}`;
}
