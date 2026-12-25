"""Small orthographic rasteriser (looking down -z) used to 'photograph' modelled leaves, stones and blades into textures."""
import numpy as np, numba as nb
@nb.njit(cache=True)
def raster(V,Nn,UV,tid,tint,rough,texs,size,wrap,zb,alb,nrm,rgh,cov):
    # V: (n,3,3) in pixels for x,y ; z any unit. texs (T,S,S,4) rgba linear-ish
    S=texs.shape[1]
    for t in range(V.shape[0]):
        x0,y0=V[t,0,0],V[t,0,1]; x1,y1=V[t,1,0],V[t,1,1]; x2,y2=V[t,2,0],V[t,2,1]
        A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(A)<1e-6: continue
        a=int(np.floor(min(x0,x1,x2))); b=int(np.ceil(max(x0,x1,x2))); c=int(np.floor(min(y0,y1,y2))); d=int(np.ceil(max(y0,y1,y2)))
        if not wrap: a=max(a,0);c=max(c,0);b=min(b,size-1);d=min(d,size-1)
        for py in range(c,d+1):
            for px in range(a,b+1):
                X=px+.5;Y=py+.5
                w0=((x1-X)*(y2-Y)-(x2-X)*(y1-Y))/A; w1=((x2-X)*(y0-Y)-(x0-X)*(y2-Y))/A; w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                z=w0*V[t,0,2]+w1*V[t,1,2]+w2*V[t,2,2]; ix=px%size; iy=py%size
                if z<=zb[iy,ix]: continue
                r=tint[t,0];g=tint[t,1];bb=tint[t,2]
                if tid[t]>=0:
                    u=w0*UV[t,0,0]+w1*UV[t,1,0]+w2*UV[t,2,0]; v=w0*UV[t,0,1]+w1*UV[t,1,1]+w2*UV[t,2,1]
                    iu=min(S-1,max(0,int(u*S))); iv=min(S-1,max(0,int(v*S)))
                    if texs[tid[t],iv,iu,3]<.5: continue
                    r*=texs[tid[t],iv,iu,0];g*=texs[tid[t],iv,iu,1];bb*=texs[tid[t],iv,iu,2]
                nx=w0*Nn[t,0,0]+w1*Nn[t,1,0]+w2*Nn[t,2,0]; ny=w0*Nn[t,0,1]+w1*Nn[t,1,1]+w2*Nn[t,2,1]; nz=w0*Nn[t,0,2]+w1*Nn[t,1,2]+w2*Nn[t,2,2]
                l=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9
                if nz<0: l=-l
                zb[iy,ix]=z; alb[iy,ix,0]=r;alb[iy,ix,1]=g;alb[iy,ix,2]=bb; nrm[iy,ix,0]=nx/l;nrm[iy,ix,1]=ny/l;nrm[iy,ix,2]=nz/l; rgh[iy,ix]=rough[t]; cov[iy,ix]=1
class Canvas:
    def __init__(s,size,ss=2,wrap=False,scale=None):
        n=size*ss; s.size=size; s.ss=ss; s.n=n; s.wrap=wrap; s.z=np.full((n,n),-1e9); s.a=np.zeros((n,n,3)); s.nm=np.zeros((n,n,3)); s.nm[...,2]=1; s.r=np.full((n,n),.8); s.c=np.zeros((n,n))
    def draw(s,V,N,UV=None,tid=None,tint=None,rough=.8,texs=None):
        """V in 0..1 canvas units (y down), z in the same unit"""
        V=np.asarray(V,float).copy(); m=len(V)
        if m==0: return
        V[...,:2]*=s.n; V[...,2]*=s.n
        if UV is None: UV=np.zeros((m,3,2))
        if tid is None: tid=np.full(m,-1)
        if tint is None: tint=np.ones((m,3))
        if texs is None: texs=np.ones((1,2,2,4))
        raster(V,np.asarray(N,float),np.asarray(UV,float),np.asarray(tid,int),np.asarray(tint,float),np.broadcast_to(np.asarray(rough,float),(m,)).copy(),texs,s.n,s.wrap,s.z,s.a,s.nm,s.r,s.c)
    def down(s):
        k=s.ss; f=lambda x:x.reshape(s.size,k,s.size,k,*x.shape[2:]).mean((1,3)); c=f(s.c); cc=np.maximum(c,1e-6)
        a=f(s.a*s.c[...,None])/cc[...,None]; n=f(s.nm*s.c[...,None]); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
        zz=np.where(s.c>0,s.z,0); z=f(zz)/cc; return a,n,z/s.n,c,f(s.r)
def dilate(img,cov,it=24):
    """bleed colour outwards so that mip levels do not darken at cut-out edges"""
    from scipy.ndimage import uniform_filter
    img=img.copy(); w=(cov>.35).astype(float); src=img*w[...,None]
    for i in range(it):
        k=3 if i<12 else 9
        ws=uniform_filter(w,k); s=np.stack([uniform_filter(src[...,c],k) for c in range(img.shape[-1])],-1); m=(w==0)&(ws>1e-6)
        src[m]=(s[m]/ws[m][:,None]); w[m]=1
    mean=(src*w[...,None]).sum((0,1))/max(w.sum(),1); src[w==0]=mean; return src
def ball(nu=10,nv=6):
    P=[];
    for i in range(nv+1):
        a=np.pi*i/nv
        for j in range(nu):
            b=2*np.pi*j/nu; P.append((np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a)))
    P=np.array(P); F=[]
    for i in range(nv):
        for j in range(nu):
            a=i*nu+j;b=i*nu+(j+1)%nu;c=a+nu;d=b+nu; F+=[(a,b,c),(b,d,c)]
    return P,np.array(F)
def rotm(ax,ang):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); c,s=np.cos(ang),np.sin(ang); x,y,z=ax
    return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
