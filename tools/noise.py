import numpy as np, numba as nb
@nb.njit(cache=True)
def _hash(ix,iz,s):
    h=(ix*374761393+iz*668265263+s*1274126177)&0xffffffff
    h=((h^(h>>13))*1274126177)&0xffffffff
    return h^(h>>16)
@nb.njit(cache=True)
def grad(ix,iz,s,fx,fz,per):
    if per>0: ix%=per; iz%=per
    a=_hash(ix,iz,s)*(6.283185307179586/4294967296.0)
    return np.cos(a)*fx+np.sin(a)*fz
@nb.njit(cache=True)
def pn(x,z,s=0,per=0):
    ix=int(np.floor(x)); iz=int(np.floor(z)); fx=x-ix; fz=z-iz
    u=fx*fx*fx*(fx*(fx*6-15)+10); v=fz*fz*fz*(fz*(fz*6-15)+10)
    a=grad(ix,iz,s,fx,fz,per); b=grad(ix+1,iz,s,fx-1,fz,per); c=grad(ix,iz+1,s,fx,fz-1,per); d=grad(ix+1,iz+1,s,fx-1,fz-1,per)
    return ((a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v)*1.5
@nb.njit(parallel=True,cache=True)
def fbm(X,Z,oct=5,s=0,lac=2.0,gain=0.5,per=0):
    o=np.zeros(X.shape); F=X.ravel(); G=Z.ravel(); O=o.ravel()
    for i in nb.prange(F.size):
        a=1.0;f=1.0;t=0.0;n=0.0;p=per
        for k in range(oct):
            t+=a*pn(F[i]*f,G[i]*f,s+k*17,p); n+=a; a*=gain; f*=lac
            if p>0: p=int(p*lac)
        O[i]=t/n
    return O.reshape(X.shape)
@nb.njit(parallel=True,cache=True)
def ridged(X,Z,oct=6,s=0,lac=2.0,gain=0.5):
    F=X.ravel(); G=Z.ravel(); O=np.zeros(F.size)
    for i in nb.prange(F.size):
        a=0.5;f=1.0;t=0.0;w=1.0
        for k in range(oct):
            n=1-abs(pn(F[i]*f,G[i]*f,s+k*31,0)); n=n*n*w; t+=n*a; w=min(1.0,max(0.0,n*2)); a*=gain; f*=lac
        O[i]=t
    return O.reshape(X.shape)
@nb.njit(parallel=True,cache=True)
def worley(X,Z,s=0,per=0,jit=1.0):
    F=X.ravel(); G=Z.ravel(); A=np.zeros(F.size); B=np.zeros(F.size); I=np.zeros(F.size)
    for i in nb.prange(F.size):
        ix=int(np.floor(F[i])); iz=int(np.floor(G[i])); d1=9.0;d2=9.0;id=0.0
        for dz in range(-2,3):
            for dx in range(-2,3):
                cx=ix+dx; cz=iz+dz; hx=cx%per if per>0 else cx; hz=cz%per if per>0 else cz
                h=_hash(hx,hz,s); h2=_hash(hx,hz,s+77)
                px=cx+0.5+jit*(h/4294967296.0-0.5); pz=cz+0.5+jit*(h2/4294967296.0-0.5)
                d=np.sqrt((px-F[i])**2+(pz-G[i])**2)
                if d<d1: d2=d1; d1=d; id=_hash(hx,hz,s+5)/4294967296.0
                elif d<d2: d2=d
        A[i]=d1;B[i]=d2;I[i]=id
    return A.reshape(X.shape),B.reshape(X.shape),I.reshape(X.shape)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
@nb.njit(cache=True)
def erode(h,n,seed,cell,rad=2,inertia=0.05,cap=5.0,mincap=0.01,dep=0.25,ero=0.25,evap=0.015,grav=6.0,life=60,mask=None):
    np.random.seed(seed); N=h.shape[0]
    for it in range(n):
        x=np.random.random()*(N-4)+1.5; y=np.random.random()*(N-4)+1.5; dx=0.0;dy=0.0;sp=1.0;w=1.0;sed=0.0
        for st in range(life):
            ix=int(x);iy=int(y);u=x-ix;v=y-iy
            a=h[iy,ix];b=h[iy,ix+1];c=h[iy+1,ix];d=h[iy+1,ix+1]
            gx=(b-a)*(1-v)+(d-c)*v; gy=(c-a)*(1-u)+(d-b)*u; h0=a*(1-u)*(1-v)+b*u*(1-v)+c*(1-u)*v+d*u*v
            dx=dx*inertia-gx*(1-inertia); dy=dy*inertia-gy*(1-inertia); l=np.sqrt(dx*dx+dy*dy)
            if l<1e-9: break
            dx/=l;dy/=l; nx=x+dx;ny=y+dy
            if nx<2 or ny<2 or nx>N-4 or ny>N-4: break
            jx=int(nx);jy=int(ny);p=nx-jx;q=ny-jy
            h1=h[jy,jx]*(1-p)*(1-q)+h[jy,jx+1]*p*(1-q)+h[jy+1,jx]*(1-p)*q+h[jy+1,jx+1]*p*q
            dh=h1-h0; C=max(-dh/cell,mincap)*sp*w*cap
            if sed>C or dh>0:
                am=min(dh,sed) if dh>0 else (sed-C)*dep
                sed-=am
                h[iy,ix]+=am*(1-u)*(1-v);h[iy,ix+1]+=am*u*(1-v);h[iy+1,ix]+=am*(1-u)*v;h[iy+1,ix+1]+=am*u*v
            else:
                am=min((C-sed)*ero,-dh); tot=0.0
                for oy in range(-rad,rad+1):
                    for ox in range(-rad,rad+1):
                        k=rad+0.5-np.sqrt((ix+ox-x)**2+(iy+oy-y)**2)
                        if k>0 and 0<=ix+ox<N and 0<=iy+oy<N: tot+=k
                for oy in range(-rad,rad+1):
                    for ox in range(-rad,rad+1):
                        k=rad+0.5-np.sqrt((ix+ox-x)**2+(iy+oy-y)**2)
                        if k>0 and 0<=ix+ox<N and 0<=iy+oy<N: h[iy+oy,ix+ox]-=am*k/tot
                sed+=am
            sp=np.sqrt(max(0.0,sp*sp-dh/cell*grav)); w*=(1-evap); x=nx;y=ny
    return h
@nb.njit(cache=True)
def pn2(x,z,s,px,pz):
    ix=int(np.floor(x)); iz=int(np.floor(z)); fx=x-ix; fz=z-iz
    u=fx*fx*fx*(fx*(fx*6-15)+10); v=fz*fz*fz*(fz*(fz*6-15)+10); x0=ix%px;x1=(ix+1)%px;z0=iz%pz;z1=(iz+1)%pz
    a=grad(x0,z0,s,fx,fz,0); b=grad(x1,z0,s,fx-1,fz,0); c=grad(x0,z1,s,fx,fz-1,0); d=grad(x1,z1,s,fx-1,fz-1,0)
    return ((a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v)*1.5
@nb.njit(parallel=True,cache=True)
def fbm2(X,Z,oct,s,px,pz,gain=.5,rid=False):
    F=X.ravel(); G=Z.ravel(); O=np.zeros(F.size)
    for i in nb.prange(F.size):
        a=1.0;f=1;t=0.0;n=0.0
        for k in range(oct):
            q=pn2(F[i]*f,G[i]*f,s+k*17,px*f,pz*f)
            if rid: q=1-2*abs(q)
            t+=a*q; n+=a; a*=gain; f*=2
        O[i]=t/n
    return O.reshape(X.shape)
