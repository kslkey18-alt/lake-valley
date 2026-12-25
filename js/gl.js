// Thin WebGL 2 layer: programs, textures, targets and the per-frame uniform block.
'use strict';
const LV=window.LV={};
LV.FIELDS=['cam','sun','sunCol','res','jit','wind','wet','fog','trueSun','cloud','cloudOff','gi','season','moon','misc','misc2','amb','prevCam','roof','spare','boat','boat2','rp0','rp1','rp2','rp3','rp4','rp5','rp6','rp7'];
LV.NL=8; // local lights
LV.block=`layout(std140) uniform Frame{mat4 uVP;mat4 uIVP;mat4 uPVP;mat4 uV;vec4 uFr[${LV.FIELDS.length}];vec4 uLP[${LV.NL}];vec4 uLC[${LV.NL}];};\n`+LV.FIELDS.map((n,i)=>`#define u_${n} uFr[${i}]`).join('\n')+'\n'+`#define RP0 ${LV.FIELDS.indexOf('rp0')}\n`;
LV.GL=class{
  constructor(gl){this.gl=gl;const g=gl;
    this.cbf=!!g.getExtension('EXT_color_buffer_float');this.cbh=this.cbf||!!g.getExtension('EXT_color_buffer_half_float');g.getExtension('OES_texture_float_linear');this.par=g.getExtension('KHR_parallel_shader_compile');
    this.aniso=g.getExtension('EXT_texture_filter_anisotropic');
    this.quad=g.createVertexArray();this.progs=[];
    const n=64+LV.FIELDS.length*4+LV.NL*8;this.frame=new Float32Array(n);this.ubo=g.createBuffer();g.bindBuffer(g.UNIFORM_BUFFER,this.ubo);g.bufferData(g.UNIFORM_BUFFER,this.frame,g.DYNAMIC_DRAW);g.bindBufferBase(g.UNIFORM_BUFFER,0,this.ubo);
  }
  set(name,a,b,c,d){const o=64+LV.FIELDS.indexOf(name)*4,f=this.frame;f[o]=a;if(b!==undefined)f[o+1]=b;if(c!==undefined)f[o+2]=c;if(d!==undefined)f[o+3]=d;}
  light(i,x,y,z,r,cr,cg,cb,k){const o=64+LV.FIELDS.length*4,f=this.frame;f.set([x,y,z,r],o+i*4);f.set([cr,cg,cb,k],o+LV.NL*4+i*4);}
  mats(vp,ivp,pvp,v){this.frame.set(vp,0);this.frame.set(ivp,16);this.frame.set(pvp,32);this.frame.set(v,48);}
  flushFrame(){const g=this.gl;g.bindBuffer(g.UNIFORM_BUFFER,this.ubo);g.bufferSubData(g.UNIFORM_BUFFER,0,this.frame);}
  // programs are started together and checked later, so drivers can compile them side by side
  program(name,vs,fs,attribs=[]){const g=this.gl,p={name,vs,fs};const mk=(t,s)=>{const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);return h};
    p.a=mk(g.VERTEX_SHADER,vs);p.b=mk(g.FRAGMENT_SHADER,fs);p.p=g.createProgram();g.attachShader(p.p,p.a);g.attachShader(p.p,p.b);attribs.forEach((n,i)=>g.bindAttribLocation(p.p,i,n));g.linkProgram(p.p);this.progs.push(p);return p;}
  ready(p){return !this.par||this.gl.getProgramParameter(p.p,this.par.COMPLETION_STATUS_KHR);}
  finish(p){const g=this.gl;if(p.u)return;if(!g.getProgramParameter(p.p,g.LINK_STATUS)){for(const h of [p.a,p.b])if(!g.getShaderParameter(h,g.COMPILE_STATUS))throw Error('shader '+p.name+': '+g.getShaderInfoLog(h));throw Error('link '+p.name+': '+g.getProgramInfoLog(p.p));}
    g.deleteShader(p.a);g.deleteShader(p.b);p.u={};p.s=[];const n=g.getProgramParameter(p.p,g.ACTIVE_UNIFORMS);g.useProgram(p.p);let unit=0;
    for(let i=0;i<n;i++){const a=g.getActiveUniform(p.p,i),nm=a.name.replace('[0]','');const l=g.getUniformLocation(p.p,a.name);if(!l)continue;p.u[nm]=l;
      const t={[g.SAMPLER_2D]:g.TEXTURE_2D,[g.SAMPLER_3D]:g.TEXTURE_3D,[g.SAMPLER_2D_ARRAY]:g.TEXTURE_2D_ARRAY,[g.UNSIGNED_INT_SAMPLER_2D]:g.TEXTURE_2D}[a.type];if(t){g.uniform1i(l,unit);p.s.push([nm,t,unit++]);}}
    if(unit>16)throw Error(p.name+' uses '+unit+' samplers');const b=g.getUniformBlockIndex(p.p,'Frame');if(b!==g.INVALID_INDEX&&b!==-1)g.uniformBlockBinding(p.p,b,0);}
  use(p,tex){const g=this.gl;if(!p.u)this.finish(p);g.useProgram(p.p);for(const [n,t,u] of p.s){const x=tex[n];if(!x)throw Error(p.name+' needs texture '+n);g.activeTexture(g.TEXTURE0+u);g.bindTexture(t,x.t||x);}return p.u;}
  tex(w,h,fmt,{filter='linear',wrap='clamp',mip=0,data=null,d=0,arr=false}={}){const g=this.gl,F={r8:[g.R8,g.RED,g.UNSIGNED_BYTE],rg8:[g.RG8,g.RG,g.UNSIGNED_BYTE],rgba8:[g.RGBA8,g.RGBA,g.UNSIGNED_BYTE],srgb8:[g.SRGB8_ALPHA8,g.RGBA,g.UNSIGNED_BYTE],rgb10:[g.RGB10_A2,g.RGBA,g.UNSIGNED_INT_2_10_10_10_REV],r16f:[g.R16F,g.RED,g.HALF_FLOAT],rg16f:[g.RG16F,g.RG,g.HALF_FLOAT],rgba16f:[g.RGBA16F,g.RGBA,g.HALF_FLOAT],r11:[g.R11F_G11F_B10F,g.RGB,g.UNSIGNED_INT_10F_11F_11F_REV],rgba32f:[g.RGBA32F,g.RGBA,g.FLOAT],r16u:[g.R16UI,g.RED_INTEGER,g.UNSIGNED_SHORT],rgba16u:[g.RGBA16UI,g.RGBA_INTEGER,g.UNSIGNED_SHORT],d24:[g.DEPTH_COMPONENT24,g.DEPTH_COMPONENT,g.UNSIGNED_INT]}[fmt];
    const T=d?(arr?g.TEXTURE_2D_ARRAY:g.TEXTURE_3D):g.TEXTURE_2D,t=g.createTexture();g.bindTexture(T,t);const lv=mip?(mip===true?Math.floor(Math.log2(Math.max(w,h)))+1:mip):1;
    d?g.texStorage3D(T,lv,F[0],w,h,d):g.texStorage2D(T,lv,F[0],w,h);const lin=filter==='linear';g.texParameteri(T,g.TEXTURE_MAG_FILTER,lin?g.LINEAR:g.NEAREST);g.texParameteri(T,g.TEXTURE_MIN_FILTER,mip?(lin?g.LINEAR_MIPMAP_LINEAR:g.NEAREST_MIPMAP_NEAREST):(lin?g.LINEAR:g.NEAREST));
    const W=x=>x==='repeat'?g.REPEAT:g.CLAMP_TO_EDGE,wr=Array.isArray(wrap)?wrap:[wrap,wrap,wrap];g.texParameteri(T,g.TEXTURE_WRAP_S,W(wr[0]));g.texParameteri(T,g.TEXTURE_WRAP_T,W(wr[1]));if(d&&!arr)g.texParameteri(T,g.TEXTURE_WRAP_R,W(wr[2]));
    if(data){g.pixelStorei(g.UNPACK_ALIGNMENT,1);d?g.texSubImage3D(T,0,0,0,0,w,h,d,F[1],F[2],data):g.texSubImage2D(T,0,0,0,w,h,F[1],F[2],data);}return {t,w,h,d,fmt,T,F,lv};}
  mips(x){const g=this.gl;g.bindTexture(x.T,x.t);g.generateMipmap(x.T);return x;}
  target(cols,depth,o={}){const g=this.gl,f=g.createFramebuffer(),C=[].concat(cols);g.bindFramebuffer(g.FRAMEBUFFER,f);C.forEach((c,i)=>c.d?g.framebufferTextureLayer(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0+i,c.t,0,o.layer||0):g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0+i,g.TEXTURE_2D,c.t,o.level||0));
    if(depth)g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,depth.t,0);if(C.length)g.drawBuffers(C.map((c,i)=>g.COLOR_ATTACHMENT0+i));const s=g.checkFramebufferStatus(g.FRAMEBUFFER);if(s!==g.FRAMEBUFFER_COMPLETE)throw Error('framebuffer '+s.toString(16));const b=C[0]||depth;return {f,w:b.w>>(o.level||0)||1,h:b.h>>(o.level||0)||1,tex:C[0]&&C[0].t,texs:C,depth,T:C[0]};}
  bind(t){const g=this.gl;g.bindFramebuffer(g.FRAMEBUFFER,t?t.f:null);g.viewport(0,0,t?t.w:g.drawingBufferWidth,t?t.h:g.drawingBufferHeight);}
  full(){const g=this.gl;g.bindVertexArray(this.quad);g.drawArrays(g.TRIANGLES,0,3);}
  free(t){const g=this.gl;if(!t)return;for(const c of (t.texs||[]).concat(t.depth||[]))g.deleteTexture(c.t);g.deleteFramebuffer(t.f);}
};
LV.M4={
  mul(a,b){const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o;},
  persp(fy,asp,n,f){const t=1/Math.tan(fy/2),o=new Float32Array(16);o[0]=t/asp;o[5]=t;o[10]=-(f+n)/(f-n);o[11]=-1;o[14]=-2*f*n/(f-n);return o;},
  view(p,yaw,pitch,roll=0){const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);let r=[cy,0,sy],f=[sy*cp,sp,-cy*cp],u=[-sy*sp,cp,cy*sp];if(roll){const c=Math.cos(roll),s=Math.sin(roll),R=r.map((v,i)=>v*c+u[i]*s);u=u.map((v,i)=>v*c-r[i]*s);r=R;}
    const o=new Float32Array(16);for(let i=0;i<3;i++){o[i*4]=r[i];o[i*4+1]=u[i];o[i*4+2]=-f[i];}const d=(a)=>-(a[0]*p[0]+a[1]*p[1]+a[2]*p[2]);o[12]=d(r);o[13]=d(u);o[14]=-d(f);o[15]=1;return o;},
  inv(m){const a=Float64Array.from(m),o=new Float64Array(16);const [a00,a01,a02,a03,a10,a11,a12,a13,a20,a21,a22,a23,a30,a31,a32,a33]=a;const b00=a00*a11-a01*a10,b01=a00*a12-a02*a10,b02=a00*a13-a03*a10,b03=a01*a12-a02*a11,b04=a01*a13-a03*a11,b05=a02*a13-a03*a12,b06=a20*a31-a21*a30,b07=a20*a32-a22*a30,b08=a20*a33-a23*a30,b09=a21*a32-a22*a31,b10=a21*a33-a23*a31,b11=a22*a33-a23*a32;const d=1/(b00*b11-b01*b10+b02*b09+b03*b08-b04*b07+b05*b06);
    o[0]=(a11*b11-a12*b10+a13*b09)*d;o[1]=(a02*b10-a01*b11-a03*b09)*d;o[2]=(a31*b05-a32*b04+a33*b03)*d;o[3]=(a22*b04-a21*b05-a23*b03)*d;o[4]=(a12*b08-a10*b11-a13*b07)*d;o[5]=(a00*b11-a02*b08+a03*b07)*d;o[6]=(a32*b02-a30*b05-a33*b01)*d;o[7]=(a20*b05-a22*b02+a23*b01)*d;o[8]=(a10*b10-a11*b08+a13*b06)*d;o[9]=(a01*b08-a00*b10-a03*b06)*d;o[10]=(a30*b04-a31*b02+a33*b00)*d;o[11]=(a21*b02-a20*b04-a23*b00)*d;o[12]=(a11*b07-a10*b09-a12*b06)*d;o[13]=(a00*b09-a01*b07+a02*b06)*d;o[14]=(a31*b01-a30*b03-a32*b00)*d;o[15]=(a20*b03-a21*b01+a22*b00)*d;return Float32Array.from(o);}
};
LV.f16=(()=>{const f=new Float32Array(1),u=new Uint32Array(f.buffer);return v=>{f[0]=v;const x=u[0],s=(x>>>16)&0x8000;let e=((x>>>23)&255)-112,m=x&0x7fffff;if(e<=0){if(e<-10)return s;m|=0x800000;const h=14-e;return s|((m+(1<<(h-1)))>>h);}if(e>=31)return s|0x7bff;const r=s|(e<<10)|(m>>13);return (m&0x1000)?r+1:r;}})();
// a height as the sum of two halves: 16 bit floats alone step by centimetres up on the hill
LV.half2=a=>{const o=new Uint16Array(a.length*2),back=h=>{const e=h>>10&31,m=h&1023,v=e?(1+m/1024)*2**(e-15):m/1024*2**-14;return h&32768?-v:v;};for(let i=0;i<a.length;i++){const h=LV.f16(a[i]);o[i*2]=h;o[i*2+1]=LV.f16(a[i]-back(h));}return o;};
LV.half=a=>{const o=new Uint16Array(a.length);for(let i=0;i<a.length;i++)o[i]=LV.f16(a[i]);return o;};
