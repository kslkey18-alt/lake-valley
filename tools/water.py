"""Lets water run down the brook until it settles. A shallow-water solver on a 16 cm grid over the real bed and the real boulders gives the level, the current and the places where water breaks white; the page draws and moves the surface from that."""
import numpy as np, numba as nb, pickle, json, os, sys, time
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, binary_dilation
from layout import *
G=9.81; DX=.15625; X0,Z0=-12.5,-265.; NX,NZ=1376,1536  # cells; even multiples of the 2048 ground grid
def bilinear_up(h): # ground is drawn and walked on bilinearly
    x=(np.arange(NX)+.5)*DX+X0; z=(np.arange(NZ)+.5)*DX+Z0; X,Z=np.meshgrid(x,z); return map_coordinates(h,[(Z+320)/.3125-.5,(X+320)/.3125-.5],order=1,mode='nearest').astype('f4'),X,Z
@nb.njit(cache=True)
def raster_top(V,F,b,own,x0,z0,dx):
    H,W=b.shape
    for k in range(len(F)):
        p=V[F[k,0]];q=V[F[k,1]];r=V[F[k,2]]; ax=(p[0]-x0)/dx-.5;az=(p[2]-z0)/dx-.5;bx=(q[0]-x0)/dx-.5;bz=(q[2]-z0)/dx-.5;cx=(r[0]-x0)/dx-.5;cz=(r[2]-z0)/dx-.5; ar=(bx-ax)*(cz-az)-(bz-az)*(cx-ax)
        if abs(ar)<1e-9: continue
        for j in range(max(0,int(np.ceil(min(az,bz,cz)))),min(H-1,int(np.floor(max(az,bz,cz))))+1):
            for i in range(max(0,int(np.ceil(min(ax,bx,cx)))),min(W-1,int(np.floor(max(ax,bx,cx))))+1):
                w0=((bx-i)*(cz-j)-(bz-j)*(cx-i))/ar;w1=((cx-i)*(az-j)-(cz-j)*(ax-i))/ar;w2=1-w0-w1
                if w0<-1e-6 or w1<-1e-6 or w2<-1e-6: continue
                y=w0*p[1]+w1*q[1]+w2*r[1]
                if y>b[j,i]: b[j,i]=y; own[j,i]=1
@nb.njit(parallel=True,cache=True,fastmath=True)
def advect(u,w,h,idx,dt,dx,nu,nw):
    s=dt/dx
    for q in nb.prange(len(idx)):
        j=idx[q,0];i=idx[q,1]
        # u lives on the face between i and i+1
        a=u[j,i];b=.25*(w[j,i]+w[j,i+1]+w[j-1,i]+w[j-1,i+1]); x=i-a*s;z=j-b*s; ix=int(np.floor(x));iz=int(np.floor(z));fx=x-ix;fz=z-iz
        nu[j,i]=(u[iz,ix]*(1-fx)+u[iz,ix+1]*fx)*(1-fz)+(u[iz+1,ix]*(1-fx)+u[iz+1,ix+1]*fx)*fz
        b=w[j,i];a=.25*(u[j,i]+u[j+1,i]+u[j,i-1]+u[j+1,i-1]); x=i-a*s;z=j-b*s; ix=int(np.floor(x));iz=int(np.floor(z));fx=x-ix;fz=z-iz
        nw[j,i]=(w[iz,ix]*(1-fx)+w[iz,ix+1]*fx)*(1-fz)+(w[iz+1,ix]*(1-fx)+w[iz+1,ix+1]*fx)*fz
@nb.njit(parallel=True,cache=True,fastmath=True)
def step(h,b,u,w,idx,dt,dx,src,fx,fz,man):
    s=dt/dx; n=len(idx); eps=1e-4; vm=.45*dx/dt
    for q in nb.prange(n):
        j=idx[q,0];i=idx[q,1]; a=u[j,i]; fx[j,i]=a*(h[j,i] if a>0 else h[j,i+1]); a=w[j,i]; fz[j,i]=a*(h[j,i] if a>0 else h[j+1,i])
    for q in nb.prange(n): # never pour out more than there is
        j=idx[q,0];i=idx[q,1]; o=(max(fx[j,i],0)+max(-fx[j,i-1],0)+max(fz[j,i],0)+max(-fz[j-1,i],0))*s
        src[j,i,1]=1. if o<=h[j,i] else h[j,i]/(o+1e-12)
    for q in nb.prange(n):
        j=idx[q,0];i=idx[q,1]; f=fx[j,i]; fx[j,i]=f*(src[j,i,1] if f>0 else src[j,i+1,1]); f=fz[j,i]; fz[j,i]=f*(src[j,i,1] if f>0 else src[j+1,i,1])
    for q in nb.prange(n):
        j=idx[q,0];i=idx[q,1]; h[j,i]=max(0.,h[j,i]-(fx[j,i]-fx[j,i-1]+fz[j,i]-fz[j-1,i])*s+src[j,i,0]*dt)
    for q in nb.prange(n):
        j=idx[q,0];i=idx[q,1]; e=b[j,i]+h[j,i]
        for k in range(2):
            jj,ii=(j,i+1) if k==0 else (j+1,i); e2=b[jj,ii]+h[jj,ii]; v=u[j,i] if k==0 else w[j,i]; hm=max(h[j,i],h[jj,ii])
            if hm<eps or (h[j,i]<eps and b[j,i]>=e2) or (h[jj,ii]<eps and b[jj,ii]>=e): v=0.
            else:
                de=max(e2,b[j,i] if h[j,i]<eps else -1e9)-max(e,b[jj,ii] if h[jj,ii]<eps else -1e9); de=e2-e; v-=9.81*de*s; hf=max(.5*(h[j,i]+h[jj,ii]),.02); v/=1+dt*9.81*man*man*abs(v)/hf**1.3333; v=min(max(v,-vm),vm)
            if k==0: u[j,i]=v
            else: w[j,i]=v
def rocks_into(b,X,Z):
    own=np.zeros(b.shape,'u1')
    if not os.path.exists('build/extra.json'): return b,own
    P=json.load(open('build/extra.json'))['props']; M={m['name']:m['lods'][min(1,len(m['lods'])-1) if m['name'][0]=='r' else 0] for m in pickle.load(open('build/props.pkl','rb')) if m['name'][:4] in('rock','clif')}; k=0
    for p in P:
        if p['m'] not in M: continue
        x,y,z=p['p']
        if not(X0+3<x<X0+NX*DX-3 and Z0+3<z<Z0+NZ*DX-3): continue
        m=M[p['m']]; c,s_=np.cos(p['y']),np.sin(p['y']); v=m['v']*p['s']; V=np.c_[c*v[:,0]+s_*v[:,2]+x,v[:,1]+y,-s_*v[:,0]+c*v[:,2]+z]; raster_top(V.astype('f8'),m['f'].astype('i8'),b,own,X0,Z0,DX); k+=1
    print('boulders in the bed',k,'cells',int(own.sum())); return b,own
def main(T_end=95.,Q=.62):
    B=np.load('build/bed.npz'); T=np.load('build/terrain.npz'); h2=B['h']; g0,X,Z=bilinear_up(h2); b=g0.copy(); b,own=rocks_into(b,X,Z); st=T['stream']; iF,iP,mo=int(T['iF']),int(T['iP']),int(T['mouth']); topY,poolY=float(T['topY']),float(T['poolY']); lev=B['lev']
    from scipy.spatial import cKDTree
    d,ix=cKDTree(st).query(np.c_[X.ravel(),Z.ravel()],distance_upper_bound=30.); d=np.minimum(d,99.).reshape(X.shape); ix=np.where(ix>=len(st),0,ix).reshape(X.shape)
    pl=B['plunge']; act=(d<6.5)|(np.hypot((X-POOL[0])/1.13,Z-POOL[1])<13)|(np.hypot(X-pl[0],Z-pl[1])<8); act[:4]=act[-4:]=False; act[:,:4]=act[:,-4:]=False; idx=np.argwhere(act).astype('i8'); print('cells',len(idx),flush=True)
    # start close to the answer: every reach filled to its sill
    n=np.array([.42,-.907]); cd=(X-FALL[0])*n[0]+(Z-FALL[1])*n[1]; upp=cd>0
    L=np.where(upp,lev[np.minimum(ix,iF-1)],np.where(ix<iP+40,poolY,lev[ix])); h=np.where(act&(d<5),np.maximum(L-b+.03,0),0).astype('f4'); h=np.where((np.hypot((X-POOL[0])/1.13,Z-POOL[1])<11)&act&~upp,np.maximum(poolY-b,0),h).astype('f4')
    u=np.zeros_like(h);w=np.zeros_like(h);fx=np.zeros_like(h);fz=np.zeros_like(h);nu=np.zeros_like(h);nw=np.zeros_like(h); src=np.zeros(h.shape+(2,),'f4'); src[...,1]=1
    a=(ix>=14)&(ix<=20)&(d<.8)&upp; src[a,0]=Q/(a.sum()*DX*DX)
    im=np.exp(-(((X-pl[0])*.907+(Z-pl[1])*.42)/1.05)**2-((((X-pl[0])*-.42+(Z-pl[1])*.907)+.35)/.55)**2)*(~upp); im/=im.sum()*DX*DX; src[...,0]+=im*Q
    lipc=act&(cd<.35)&(b>poolY+1.1)&(np.hypot(X-FALL[0],Z-FALL[1])<9); lake=act&(b<-.0)&((X<0)|(ix>mo-12)); dt=.0085; ns=int(T_end/dt); av0=int(ns*.72); acc=[np.zeros(h.shape,'f8') for _ in range(5)]; m=0; t0=time.time(); fd=np.array([-.42,.907])
    ox=X-pl[0]; oz=Z-pl[1]; r_=np.hypot(ox/1.35,oz)+1e-3; amp=5.2*np.exp(-((r_-1.15)/.62)**2)*(~upp)*act; shu=(amp*ox/np.hypot(ox,oz).clip(.1)).astype('f4'); shw=(amp*oz/np.hypot(ox,oz).clip(.1)).astype('f4')
    for k in range(ns):
        advect(u,w,h,idx,dt,DX,nu,nw); u,nu=nu,u; w,nw=nw,w
        u+=dt*shu; w+=dt*shw # the fall hits the pool and shoves water outwards
        step(h,b,u,w,idx,dt,DX,src,fx,fz,.036); h[lipc]=0; h[lake]=np.maximum(0,-b[lake])
        if k>av0 and k%4==0: acc[0]+=h; acc[1]+=u; acc[2]+=w; acc[3]+=(h*1.)**2; acc[4]+=(h>.012); m+=1
        if k%2500==0: print('t %5.1f  volume %.1f  vmax %.2f'%(k*dt,h.sum()*DX*DX,max(np.abs(u).max(),np.abs(w).max())),'%.0fs'%(time.time()-t0),flush=True)
    H=acc[0]/m; U=acc[1]/m; Wv=acc[2]/m; var=np.sqrt(np.maximum(acc[3]/m-H*H,0)); wetf=acc[4]/m; U=.5*(U+np.roll(U,1,1)); Wv=.5*(Wv+np.roll(Wv,1,0))
    np.savez_compressed('build/water_raw.npz',h=H.astype('f4'),u=U.astype('f4'),w=Wv.astype('f4'),var=var.astype('f4'),wet=wetf.astype('f4'),b=b.astype('f4'),g=g0,own=own,act=act,im=im.astype('f4'),d=d.astype('f4'),ix=ix.astype('i4')); print('done',time.time()-t0)
if __name__=='__main__': main(float(sys.argv[1]) if len(sys.argv)>1 else 95.)
