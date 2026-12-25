"""Turns the settled run into what the page needs: level carried under the banks, current, foam that trails downstream, damp edge; and the fall as the paths its parcels take."""
import numpy as np, numba as nb, pickle, json
from scipy.ndimage import gaussian_filter1d, label, gaussian_filter, distance_transform_edt, binary_dilation, uniform_filter, map_coordinates
from layout import *; from noise import fbm, ss; from bed import up2
from water import DX,X0,Z0,NX,NZ
@nb.njit(parallel=True,cache=True)
def carry(F,S,u,w,idx,dt,tau,n):
    A=F.copy();B=F.copy()
    for k in range(n):
        for q in nb.prange(len(idx)):
            j=idx[q,0];i=idx[q,1]; x=i-u[j,i]*dt/.15625;z=j-w[j,i]*dt/.15625; x=min(max(x,0.),F.shape[1]-1.01);z=min(max(z,0.),F.shape[0]-1.01); a=int(x);b=int(z);f=x-a;g=z-b; v=(A[b,a]*(1-f)+A[b,a+1]*f)*(1-g)+(A[b+1,a]*(1-f)+A[b+1,a+1]*f)*g; B[j,i]=v+dt*(S[j,i]*(1-v)-v/tau[j,i])
        A,B=B,A
    return A
def main():
    R=np.load('build/water_raw.npz'); h,u,w,b,g,act,im,var=[R[k].astype('f8') for k in('h','u','w','b','g','act','im','var')]; act=act>0; wet=(h>.022)&act; lb_,n_=label(wet); sz=np.bincount(lb_.ravel()); wet&=(sz[lb_]>500); eta=b+h; own=R['own']>0
    sp=np.hypot(u,w); E=.5*sp**2+9.81*eta; E=np.where(wet,E,np.nan); 
    def grad(f): # one-sided where a neighbour is dry
        r=np.roll(f,-1,1)-f; l=f-np.roll(f,1,1); gx=np.where(np.isnan(r),l,np.where(np.isnan(l),r,.5*(r+l))); r=np.roll(f,-1,0)-f; l=f-np.roll(f,1,0); gz=np.where(np.isnan(r),l,np.where(np.isnan(l),r,.5*(r+l))); return np.nan_to_num(gx)/DX,np.nan_to_num(gz)/DX
    ex,ez=grad(E); D=np.maximum(0,-(u*ex+w*ez)); fr=sp/np.sqrt(9.81*np.maximum(h,.03)); S=np.clip((D-.7)/3.2,0,2.2)+np.clip((fr-1.0)*1.1,0,1.2)*(sp>.6)+np.clip(var*12-.2,0,.8)*(h>.05); S=np.where(wet,S,0); S=gaussian_filter(S,.8); I=im/im.max(); S+=9*gaussian_filter(I,1.6)
    q=np.argwhere(wet); F=carry(np.zeros_like(h),S,u,w,q,.05,np.where(h>.75,3.6,1.7),300); F=np.where(wet,F,0); print('foam mean',F[wet].mean(),'share above .5',(F[wet]>.5).mean())
    # level carried on under the banks so that the ground itself draws the waterline
    ds,(jj,ii)=distance_transform_edt(~wet,return_indices=True); et=np.where(wet,eta,eta[jj,ii]); w_=wet.astype(float); sm=gaussian_filter(np.where(wet,eta,0),1.1)/np.maximum(gaussian_filter(w_,1.1),1e-6); et=np.where(wet,.45*eta+.55*sm,et)
    for s_ in(1.0,2.0): k=np.where(ds>0,1,0); et=np.where(ds>0,gaussian_filter(et,s_),et)
    # over boulders the sheet passes underneath
    keep=(ds*DX<1.15)&act&((g>et-.02)|wet|own); keep&=~((ds>1.5)&(g<et-.05)&~own)
    ax=lambda a:.25*(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2]); e2=ax(et); k2=ax(keep.astype(float))>.6; f2=ax(gaussian_filter(np.where(wet,F,F[jj,ii]),.7)); uu=ax(np.where(wet,u,u[jj,ii]*np.exp(-ds*DX/.35))); ww=ax(np.where(wet,w,w[jj,ii]*np.exp(-ds*DX/.35))); g2=ax(g); above=g2-e2
    near=ax((ds*DX<4).astype(float))>.5; T=np.load('build/terrain.npz')
    enc=lambda v:np.clip(np.round((np.sign(v)*np.sqrt(np.minimum(np.abs(v)/4.,1))*.5+.5)*255),0,255); sh=np.where(near,np.clip(above/1.6+.5,0,1),1.)
    flow=np.stack([enc(uu),enc(ww),np.clip(np.round(np.minimum(f2,1)*255),0,255),np.round(sh*255)]).astype('u1'); flow[:2,~near]=enc(0.); flow[2,~near]=0
    # sheet kept to where it can be seen; the lake takes over at the mouth
    Xc=(np.arange(NX//2)+.5)*2*DX+X0; Zc=(np.arange(NZ//2)+.5)*2*DX+Z0; XX,ZZ=np.meshgrid(Xc,Zc); lake=map_coordinates(T['dl'],[(ZZ+320)/.625-.5,(XX+320)/.625-.5],order=1); fade=ss(1.5,-2.5,lake); e2=np.where(k2,e2-.10*fade*(e2<.25),e2); k2&=~((e2<-.06)|((lake<-3.5)&(e2<.25))); lvl=np.where(k2,e2,-9)
    B=np.load('build/bed.npz')['h']; T1=np.load('build/terrain.npz')['h']; base=up2(np.round((T1+12)/142*65535)/65535*142-12); i0=int((X0+320)/.3125); j0=int((Z0+320)/.3125); sub=(slice(j0,j0+NZ//2),slice(i0,i0+NX//2)); res=(B-base)[sub]; print('ground detail',np.abs(res).max(),'outside',np.abs(np.delete(np.delete(B-base,np.arange(j0,j0+NZ//2),0),np.arange(i0,i0+NX//2),1)).max(), 'sheet cells',int(k2.sum()))
    np.savez_compressed('build/water.npz',eta=lvl.astype('f4'),flow=flow,res=res.astype('f4'),wet=ax(wet.astype(float))>.5,x0=X0,z0=Z0)
NU,NT=48,72; TMAX=2.6
def fall():
    """parcels leave the lip with the speed the brook gives them, fall freely, glance off whatever sticks out of the wall"""
    R=np.load('build/water_raw.npz'); h,b,u,w=[R[k].astype('f8') for k in('h','b','u','w')]; T=np.load('build/terrain.npz'); topY,poolY=float(T['topY']),float(T['poolY']); n=np.array([.42,-.907]); tn=np.array([.907,.42]); S=lambda f,x,z:map_coordinates(f,[(np.asarray(z)-Z0)/DX-.5,(np.asarray(x)-X0)/DX-.5],order=1,mode='nearest')
    t=np.linspace(-3,3,241); c0=1.05; x=FALL[0]+n[0]*c0+tn[0]*t; z=FALL[1]+n[1]*c0+tn[1]*t; hh=S(h,x,z); vn=-(S(u,x,z)*n[0]+S(w,x,z)*n[1]); vt=S(u,x,z)*tn[0]+S(w,x,z)*tn[1]; q=np.maximum(hh*vn,0); q=gaussian_filter(q,3); on=np.where(q>.03*q.max())[0]; a_,b_=on[0],on[-1]; print('lip from',t[a_].round(2),'to',t[b_].round(2),'speed',(q*vn).sum()/q.sum(),'flow',q.sum()*.025)
    k=np.linspace(a_,b_,NU); f=lambda v:np.interp(k,np.arange(241),gaussian_filter(v,4)); P=np.stack([f(x),f(S(b,x,z)+hh*.75),f(z)],1); V=np.stack([-n[0]*f(vn)+tn[0]*f(vt)*.5,np.zeros(NU),-n[1]*f(vn)+tn[1]*f(vt)*.5],1); sp=np.clip(-(V[:,0]*n[0]+V[:,2]*n[1]),1.25,1.9); V[:,0]+=-n[0]*(sp-(-(V[:,0]*n[0]+V[:,2]*n[1]))); V[:,2]+=-n[1]*(sp-(-(V[:,0]*n[0]+V[:,2]*n[1])))
    out=np.zeros((NT,NU,4),'f4'); dt=TMAX/(NT-1); sub=12; air=np.zeros(NU); s=(np.linspace(-1,1,NU)); V[:,0]+=tn[0]*s*.22; V[:,2]+=tn[1]*s*.22; land=np.full(NU,TMAX); hits=0
    for i in range(NT):
        out[i,:,:3]=P; out[i,:,3]=np.clip(air,0,1)
        for _ in range(sub):
            e=dt/sub; V[:,1]-=9.81*e; Vm=np.linalg.norm(V,axis=1); V-=V*(.018*Vm)[:,None]*e; Q=P+V*e; g=S(b,Q[:,0],Q[:,2]); m=(Q[:,1]<g)&(g>poolY+1.0)&(P[:,1]>poolY+1.2); air+=e*.42
            if m.any(): # glance off the ledge: keep what runs along it, lose most of the rest, slide outwards
                hits+=int(m.sum()); o=.35; gx=(S(b,Q[:,0]+o,Q[:,2])-S(b,Q[:,0]-o,Q[:,2]))/(2*o); gz=(S(b,Q[:,0],Q[:,2]+o)-S(b,Q[:,0],Q[:,2]-o))/(2*o); N=np.stack([-gx,np.ones(NU),-gz],1); N/=np.linalg.norm(N,axis=1,keepdims=True); vn_=(V*N).sum(1); W=V-N*vn_[:,None]*1.18; W*=.62; W[:,0]-=n[0]*.9; W[:,2]-=n[1]*.9; V=np.where(m[:,None],W,V); Q=np.where(m[:,None],np.c_[P[:,0]-n[0]*.03,np.maximum(g+.03,P[:,1]),P[:,2]-n[1]*.03],Q); air+=m*.05
            new=(Q[:,1]<poolY)&(land>=TMAX); land=np.where(new,i*dt+_*e,land); P=np.where((P[:,1]<poolY-.3)[:,None],P,Q)
    for i in range(NT): # neighbours pull on each other: after a ledge the water closes up into sheets again
        k_=1.6*ss(.35,1.1,i*dt)
        if k_>.05: out[i,:,:3]=gaussian_filter1d(out[i,:,:3],k_,axis=0,mode='nearest')
        o_=out[i][:,[0,2]]-np.median(out[i][:,[0,2]],0); d_=np.linalg.norm(o_,axis=1)+1e-6; out[i][:,[0,2]]=np.median(out[i][:,[0,2]],0)+o_*(1.75*np.tanh(d_/1.75)/d_)[:,None] # no strand strays far from the rest
    ld=np.array([[np.interp(land[i],np.arange(NT)*dt,out[:,i,c]) for c in(0,2)] for i in range(NU)]); print('landing after',land.min().round(2),land.max().round(2),'centre',ld.mean(0).round(2),'spread',ld.std(0).round(2),'glances',hits)
    fl=f(q); fl/=fl.max(); mid=np.array([ld.mean(0)[0],poolY+8,ld.mean(0)[1]]); print('mid',mid.round(2)); np.savez('build/fall.npz',mid=mid,p=out-np.r_[mid,0].astype('f4'),land=land.astype('f4'),flux=fl.astype('f4'),dt=dt,centre=np.r_[ld.mean(0)[0],poolY,ld.mean(0)[1]])
if __name__=='__main__': main(); fall()
