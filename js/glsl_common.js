// Shared shader text: frame block, packing, height lookup, noise, wind, sky lookups.
'use strict';
{const L=window.LV;L.S={};
L.S.head=`#version 300 es
precision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;precision highp sampler2DArray;precision highp usampler2D;
`+L.block+`
#define PI 3.14159265
#define uCam u_cam.xyz
#define uTime u_cam.w
#define uL u_sun.xyz
float sat(float x){return clamp(x,0.,1.);} vec3 sat3(vec3 x){return clamp(x,0.,1.);} float sq(float x){return x*x;}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 toLin(vec3 c){return c*c*(c*.305306+.682171)+c*.012523;}
vec2 sg(vec2 v){return vec2(v.x>=0.?1.:-1.,v.y>=0.?1.:-1.);}
vec2 octE(vec3 n){n/=abs(n.x)+abs(n.y)+abs(n.z);vec2 p=n.y>=0.?n.xz:(1.-abs(n.zx))*sg(n.xz);return p*.5+.5;}
vec3 octD(vec2 e){e=e*2.-1.;vec3 n=vec3(e.x,1.-abs(e.x)-abs(e.y),e.y);if(n.y<0.)n.xz=(1.-abs(n.zx))*sg(n.xz);return normalize(n);}
vec2 hemiE(vec3 d){d.y=max(d.y,0.);d/=abs(d.x)+d.y+abs(d.z);return vec2(d.x+d.z,d.x-d.z)*.5+.5;}
vec3 hemiD(vec2 e){e=e*2.-1.;vec2 p=vec2(e.x+e.y,e.x-e.y)*.5;return normalize(vec3(p.x,1.-abs(p.x)-abs(p.y),p.y));}
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 hash2(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
// roof over the walker: keeps rain, snow and wetness off what stands under it
float roofed(vec3 p){vec2 d=abs(p.xz-u_roof.xy);return step(d.x,u_roof.z)*step(d.y,u_roof.w)*step(p.y,max(u_spare.x,u_spare.z-.69*abs(p.x-u_spare.w)));}
float ign(vec2 p){p+=5.588238*mod(u_jit.z,64.);return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
`;
L.S.hgt=`uniform sampler2D tHgt,tHgtO;
float hgt(vec2 p){return max(abs(p.x),abs(p.y))<319.?dot(textureLod(tHgt,p/640.+.5,0.).rg,vec2(1.)):textureLod(tHgtO,p/5120.+.5,0.).r;}
`;
L.S.hgtC=`uniform sampler2D tHgt;
float hgt(vec2 p){return dot(textureLod(tHgt,p/640.+.5,0.).rg,vec2(1.));}
`;
// wind: gust field rolls across the valley, leaves flutter on top of it
L.S.wind=`uniform sampler2D tNoise;
float gust(vec2 p){vec2 q=p*.0075-u_wind.xy*u_wind.w*.045;return textureLod(tNoise,q,0.).r*.7+textureLod(tNoise,q*3.1+.37,0.).r*.3;}
vec3 sway(vec3 wp,float hgtAbove,float flex,float leaf,float seed){float g=gust(wp.xz),s=u_wind.z;float h=hgtAbove;
 float a=s*(g*1.5-.15)+s*.22*sin(uTime*(1.1+seed*.5)+seed*17.+h*.12);vec3 o=vec3(u_wind.x,0.,u_wind.y)*a*h*h*.0016*flex;o.y-=dot(o.xz,o.xz)/max(h,.5)*.5;
 float f=leaf*(.18+s)*(.35+g);float p=dot(wp,vec3(1.7,1.3,2.1))+seed*20.;o+=vec3(sin(uTime*3.1+p*1.3),sin(uTime*4.3+p*2.1),cos(uTime*3.7+p*1.7))*.028*f+vec3(u_wind.x,-.25,u_wind.y)*leaf*s*g*.10;return o;}
`;
// sky view table: azimuth from the true sun against squashed elevation
L.S.skyv=`uniform sampler2D tSkyV;
vec3 skyV(vec3 d){float e=asin(clamp(d.y,-1.,1.));float v=.5+.5*sign(e)*sqrt(abs(e)/(PI*.5));vec2 s=u_trueSun.xz;float l=length(d.xz)*length(s);float c=l>1e-5?dot(d.xz,s)/l:1.;float u=acos(clamp(c,-1.,1.))/PI;return textureLod(tSkyV,vec2(u*.984375+.0078125,v*.984375+.0078125),0.).rgb;}
`;
L.S.fsq=L.S.head+`out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}`;
// G-buffer: rgb sqrt albedo + occlusion ; octahedral normal, roughness, class (0 solid, 1 leaf, 2 mirror/water, 3 glowing)
L.S.gout=`layout(location=0) out vec4 g0;layout(location=1) out vec4 g1;
void gbuf(vec3 alb,float ao,vec3 n,float rough,float cls){g0=vec4(sqrt(clamp(alb,0.,1.)),ao);g1=vec4(octE(n),rough,cls/3.+.01);}
`;
L.S.wpos=`uniform sampler2D tD;
vec3 wposAt(vec2 uv,float d){vec4 p=uIVP*vec4(vec3(uv,d)*2.-1.,1.);return p.xyz/p.w;}
vec3 rayAt(vec2 uv){vec4 p=uIVP*vec4(uv*2.-1.,1.,1.);return normalize(p.xyz/p.w-uCam);}
`;
}
