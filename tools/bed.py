"""Cuts the stream bed at twice the resolution of the ground: a mountain brook of steps and small pools, a plunge basin where the fall lands, banks that rise out of the water. Writes build/bed.npz (2048 grid) and puts a matching copy back into build/terrain.npz."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from noise import *; from layout import *
def up2(h):
    """the same quarter-point cubic the page uses to double the grid; keep in step with world.js"""
    def ax(a):
        p=np.pad(a,((0,0),(2,2)),mode='edge'); n=a.shape[1]; g=lambda k:p[:,2+k:2+k+n]
        c=lambda t:(-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3)
        w=c(.75); l=g(-2)*w[0]+g(-1)*w[1]+g(0)*w[2]+g(1)*w[3]; w=c(.25); r=g(-1)*w[0]+g(0)*w[1]+g(1)*w[2]+g(2)*w[3]
        # at a cliff the cubic would throw up spikes on the edge: there it keeps between its two neighbours
        st=np.maximum.reduce([g(k) for k in(-2,-1,0,1,2)])-np.minimum.reduce([g(k) for k in(-2,-1,0,1,2)])>2.5; l=np.where(st,np.clip(l,np.minimum(g(-1),g(0)),np.maximum(g(-1),g(0))),l); r=np.where(st,np.clip(r,np.minimum(g(0),g(1)),np.maximum(g(0),g(1))),r)
        o=np.empty((a.shape[0],2*n),'f4'); o[:,0::2]=l;o[:,1::2]=r; return o
    return ax(ax(h.astype('f4')).T).T
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
if __name__=='__main__':
    T=dict(np.load('build/terrain_v1.npz')); st=T['stream']; W=T['sW']; iF,iP,mo=int(T['iF']),int(T['iP']),int(T['mouth']); poolY=float(T['poolY']); topY=float(T['topY']); n=len(st); s=np.arange(n)*.25; rng=np.random.default_rng(12)
    # levels: each reach is a pool held up by a sill of boulders
    lev=np.empty(n); dep=np.empty(n); crest=[]
    def reaches(a,b,la,lb,lo,hi):
        """step-pool profile from index a to b, level la to lb"""
        x=[a]; 
        while x[-1]<b-int(lo*4): x.append(min(b,x[-1]+int(rng.uniform(lo,hi)*4)))
        x[-1]=b; x=np.array(x); m=len(x)-1; base=np.interp(x[:-1],np.arange(a,b),W[a:b]) if False else None
        ref=np.minimum.accumulate(gaussian_filter(W,10)[a:b+1]); L=np.array([ref[x[i]-a]*.35+ref[min(x[i+1],b)-a]*.65 for i in range(m)]); L=np.minimum.accumulate(L); L[0]=la
        for i in range(m):
            k=np.arange(x[i],x[i+1]); u=(k-x[i])/max(1,x[i+1]-x[i]); lev[k]=L[i]; d=rng.uniform(.46,.72); dep[k]=.22+(d-.22)*np.sin(np.pi*np.clip(u,0,1)**.62)**1.0*(1-.25*u); crest.append((x[i+1]-1,L[i]))
        return L
    reaches(0,iF-14,float(W[0]),topY,2.4,4.0); lev[iF-14:iF+2]=topY; dep[iF-14:iF+2]=.26; k=(lev[:iF-14]<topY); lev[:iF-14][k]=topY
    lev[iF:iP+40]=poolY; dep[iF:iP+40]=.8; dep[iP+24:iP+40]=np.linspace(.8,.30,16); crest.append((iP+39,poolY)); reaches(iP+40,mo-10,poolY-.22,.02,4.0,8.0); lev[mo-10:]=0.; dep[mo-10:]=np.linspace(.4,.9,n-mo+10)
    lev[iP+40:]=np.maximum(lev[iP+40:],0); ls=lev.copy(); ds_=dep.copy(); 
    for a,b in((0,iF-2),(iP+40,mo-10)): ls[a:b]=gaussian_filter(lev[a:b],1.1,mode='nearest'); ds_[a:b]=gaussian_filter(dep[a:b],1.0,mode='nearest')
    N=2048; c=(np.arange(N)+.5)*CORE/N-CORE/2; X,Z=np.meshgrid(c,c); h=up2(T['h']); near=(np.abs(X-94)<125)&(np.abs(Z+145)<135); P=np.c_[X[near],Z[near]]; F=lambda v,x=99.:(lambda o:(o.__setitem__(near,v),o)[1])(np.full((N,N),x))
    up=lambda k:map_coordinates(T[k],[(Z[near]+320)/.625-.5,(X[near]+320)/.625-.5],order=1,mode='nearest'); cd=up('cd'); ct=up('ct'); Xn,Zn=P.T; hn=h[near].astype(float)
    # the brook above the fall and the brook below it are cut separately
    pre=np.array([st[iF]+(st[iF]-st[iF-6])/np.linalg.norm(st[iF]-st[iF-6])*.25*k for k in range(1,30)]); U=np.r_[st[:iF+1],pre]; d0,i0=cKDTree(U).query(P); i0=np.minimum(i0,iF-1); d1,i1=cKDTree(st[iP-8:]).query(P); i1=np.minimum(i1+iP-8,n-1)
    # basin: a wide pool and, against the cliff, the hole the falling water has dug
    fd=np.array([-.42,.907]); pl=np.array(FALL)+fd*4.3; w2=1.0*fbm(Xn/4.5,Zn/4.5,3,55)+.35*fbm(Xn/1.4,Zn/1.4,2,56)
    a=np.hypot((Xn-POOL[0]+.6)/1.13,Zn-POOL[1]-.2)-7.6+w2; b=np.hypot((Xn-pl[0])*.907+(Zn-pl[1])*.42,((Xn-pl[0])*-.42+(Zn-pl[1])*.907)/1.15)-4.0+.6*w2; q=smin(a,b,3.2) # signed distance to the waterline
    depth=np.where(q<0,1.75*(1-np.exp(q/2.6)),0); deep=.9*np.exp(-((Xn-pl[0])**2+(Zn-pl[1])**2)/7.); fine=.05*fbm(Xn/.8,Zn/.8,3,57)
    basin=np.where(q<0,poolY-depth-deep*(q<0)*ss(0,-1.5,q),poolY+np.maximum(q,0)*(.24+.10*fbm(Xn/6,Zn/6,2,58))+np.maximum(q-1.3,0)*.6)+fine; basin=np.where(q>7,99,basin)
    wob=fbm(Xn/4.2,Zn/4.2,3,33)*.42+fbm(Xn/1.3,Zn/1.3,2,34)*.14
    tg=np.gradient(st,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); lb=gaussian_filter(lev,7,mode='nearest'); lb[iF-14:iF+60]=lev[iF-14:iF+60]; ang=.75*np.sin(s/5.3+2*np.sin(s/13.))
    def channel(d,ix,hw):
        # sills run aslant and ragged across the brook, never square to it
        sd=np.clip((Xn-st[ix,0])*-tg[ix,1]+(Zn-st[ix,1])*tg[ix,0],-3,3); lim=np.where(ix<iF,iF-15,n-1); lo_=np.where(ix<iF,0,iP); j=np.clip(np.round(ix+(sd*np.tan(ang[ix])+1.1*fbm(Xn/1.9,Zn/1.9,3,39))*4),0,n-1).astype(int); j=np.where((ix>=lo_)&(ix<=lim),np.clip(j,lo_,lim),ix)
        u=np.clip(d/np.maximum(hw,.6),0,3); wy=ls[j]+(lb[ix]-ls[j])*ss(.95,1.7,u); dd=ds_[j]; bed=wy-dd*(1-.62*np.minimum(u,1)**2.2)+.05*fbm(Xn/.9,Zn/.9,3,37)*(u<1.4); sl=.62+.30*fbm(Xn/8,Zn/8,2,38); bank=wy-dd*.38+np.maximum(d-hw,0)*sl; return np.where(d<hw,bed,np.maximum(bed,bank)),wy
    hw0=1.5+wob*.5+.25*np.clip((iF-i0)*.05,0,1); hw1=T['swid'][i1]*1.02+.25+wob; c0,wy0=channel(d0,i0,hw0); c1,wy1=channel(d1,i1,hw1); c1=np.where(i1<iP+2,99,c1)
    def fit(h,sh,lev,out,mk): # carve down to the shape; near the water also build up to it
        lo=np.minimum(h,sh); hi=np.where(out<3.2,np.maximum(lo,np.minimum(sh,lev+.55)),lo); return h*(1-mk)+hi*mk
    upper=fit(hn,c0,wy0,d0-hw0,ss(12,8,d0)); low=np.minimum(basin,c1); lv=np.where((i1<iP+44)&(q<4),poolY,wy1); outw=np.minimum(q,np.where(i1<iP+2,99,d1-hw1)); lower=fit(hn,low,lv,outw,np.maximum(ss(12,8,d1)*ss(mo+20,mo-16,i1.astype(float)),ss(7,4,q)))
    lip=(i0>=iF-18)&(d0<1.9); upper=np.where(lip,np.minimum(upper,topY-.26+.16*(d0/1.5)**2),upper)
    cut=np.where(b<.8,np.maximum(1.9,.2),.2); kc=cd>np.where(np.hypot(Xn-pl[0],Zn-pl[1])<5.2,1.5,.2); h1n=np.where(kc,upper,lower); h1=h.copy(); h1[near]=h1n; d=F(np.where(kc,d0,d1)); hw=F(np.where(kc,hw0,hw1),2.); wy=F(np.where(kc,wy0,lv),0.); Qf=F(np.where(kc,99,q)); reachf=F(np.where(kc,d0-hw0,outw))
    h1=h1.astype('f4'); print('changed cells',int((np.abs(h1-h)>.004).sum()),'max',float(np.abs(h1-h).max()))
    np.savez_compressed('build/bed.npz',h=h1,lev=lev,dep=dep,crest=np.array(crest),plunge=pl)
    T['h']=.25*(h1[0::2,0::2]+h1[1::2,0::2]+h1[0::2,1::2]+h1[1::2,1::2]); T['sW']=ls
    # shingle where the brook can reach, damp ground a little further
    ac=(np.arange(1024)+.5)*.625-320; XX,ZZ=np.meshgrid(ac,ac); h0=T['h']; av=lambda a:.25*(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2]); D1=av(d); WY=av(wy); Q=av(Qf); reach=av(reachf); above=h0-WY; nz=fbm(XX/2.2,ZZ/2.2,3,91)*.22; reg=(D1<9)|(Q<6)
    pb=ss(.42,.16,above+nz)*(reach<2.6); T['pebble']=np.where(reg&(D1<7)|(Q<4),np.clip(np.maximum(pb,T['pebble']*(above<.7)*ss(2.4,1.2,reach)),0,1),T['pebble']).astype('f4'); T['wet']=np.clip(np.maximum(T['wet'],ss(5,.6,reach)),0,1).astype('f4')
    for k_ in('litter','grass','path','flowers'): T[k_]=(T[k_]*np.where(reg,1-T['pebble'],1)).astype('f4')
    g=(1-T['path'])*(1-T['pebble'])*(1-T['rock'])*(1-T['litter']*.78); T['grass']=np.where(reg&(reach>.2),np.maximum(T['grass'],g*.9*(above>.25)),T['grass']).astype('f4'); T['pd']=np.where(Q<20,Q+7.6,T['pd']).astype('f4')
    gy,gx=np.gradient(T['h'],.625); T['slope']=np.hypot(gx,gy).astype('f4'); np.savez_compressed('build/terrain.npz',**T)
