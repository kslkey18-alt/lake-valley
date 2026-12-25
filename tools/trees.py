"""Trees and shrubs. Broadleaf crowns come from space colonisation, spruces from whorls. Each returns LOD0/LOD1 meshes and an opacity volume for the ray tracer."""
import numpy as np, sys, numba as nb
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from mesh import *; from noise import fbm, ss
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def ell(rng,n,c,r,shell=.35):
    p=unit(rng.normal(size=(n,3)))*(shell+(1-shell)*rng.random((n,1)))**(1/2.); return np.asarray(c)+p*np.asarray(r)
def colonise(rng,trunk,A,D=.32,di=3.2,dk=.75,trop=(0,.10,0),it=140,wob=.18,maxn=6000,par=None):
    N=[np.array(p,float) for p in trunk]; par=[-1]+list(range(len(trunk)-1)) if par is None else list(par); A=A.copy(); trop=np.array(trop)
    for k in range(it):
        if len(A)==0 or len(N)>maxn: break
        t=cKDTree(np.array(N)); d,i=t.query(A); m=d<di
        if not m.any(): di*=1.4; continue
        acc={}
        dirs=unit(A[m]-np.array(N)[i[m]])
        for j,v in zip(i[m],dirs): acc.setdefault(j,[]).append(v)
        new=[]
        for j,v in acc.items():
            v=np.mean(v,0); g=N[j]-N[par[j]] if par[j]>=0 else np.array([0,1.,0]); v=unit(v+.35*unit(g)+trop+rng.normal(0,wob,3)); p=N[j]+v*D; new.append((p,j))
        n0=len(N)
        for p,j in new:
            N.append(p);par.append(j)
        d,_=cKDTree(np.array(N[n0:])).query(A); A=A[d>dk]
        if len(new)==0: break
    return np.array(N),np.array(par)
def radii(N,par,rt,tip=.007,e=2.25):
    n=len(N); r=np.zeros(n); ch=np.zeros(n,int); 
    for i in range(n):
        if par[i]>=0: ch[par[i]]+=1
    acc=np.zeros(n)
    for i in range(n-1,-1,-1):
        r[i]=max(tip,acc[i]**(1/e)); 
        if par[i]>=0: acc[par[i]]+=r[i]**e*1.012
    k=np.log(rt/tip)/np.log(max(r[0],tip*1.5)/tip); r=tip*(r/tip)**k; return r,ch
def chains(N,par,r):
    kids=[[] for _ in N]
    for i,p in enumerate(par):
        if p>=0: kids[p].append(i)
    out=[]; st=[(0,-1)]
    while st:
        i,p=st.pop(); c=[p,i] if p>=0 else [i]
        while kids[i]:
            ks=sorted(kids[i],key=lambda q:-r[q]); 
            for q in ks[1:]: st.append((q,i))
            i=ks[0]; c.append(i)
        out.append(c)
    return out
def simp(P,R,tol):
    keep=[0]; n=len(P); i=0
    while i<n-1:
        j=min(n-1,i+1)
        while j<n-1:
            q=j+1; a=P[i];b=P[q];d=b-a;L=np.linalg.norm(d)+1e-9; m=P[i+1:q]; t=np.clip(((m-a)@d)/L**2,0,1); e=np.linalg.norm(m-(a+t[:,None]*d),axis=1).max()
            if e>tol*(1+R[i]*6) or L>2.6: break
            j=q
        keep.append(j); i=j
    return keep
def wood(M,N,par,r,mat,rmin,sides,tile=1.,flare=None,tol=.02,seed=0,ao=None,H=10.,bcol=None):
    """tapered tubes with a root flare; child limbs start inside the parent"""
    S=N.copy()
    for k in range(2):
        c=np.zeros_like(S); w=np.zeros(len(S)); np.add.at(c,par[1:],S[1:]); np.add.at(w,par[1:],1); m=(w==1); m[0]=False; m&=(par>=0); S[m]=.5*S[m]+.25*S[par[m]]+.25*c[m]
    for ci,c in enumerate(chains(S,par,r)):
        c=np.array(c); keep=r[c]>=rmin; 
        if ci>0: keep[0]=keep[1] if len(c)>1 else False
        c=c[:np.argmin(keep)] if not keep.all() else c
        if len(c)<2: continue
        R=r[c].copy(); 
        if ci>0: R[0]=min(R[0],R[1]*1.30)
        P=S[c]; k=simp(P,R,tol); P,Rk=P[k],R[k]; n=sides(R.max()); fl=None
        if ci==0 and flare:
            y=np.array([-.45,-.1,.12,.35,.7,1.15]); base=P[0]; P=np.r_[base+np.c_[0*y,y,0*y],P[P[:,1]>base[1]+1.5]]; Rk=np.r_[[Rk[0]]*len(y),Rk[-(len(P)-len(y)):]] if len(P)>len(y) else np.full(len(y),Rk[0]); ph=seed*1.7
            def fl(L,a,P=P,base=base): h=np.clip((P[:,1]-base[1]),0,9)[:,None]; g=np.exp(-h/.42); lob=.5+.5*np.sin(a*5+ph)+.35*np.sin(a*3+ph*2.1); return 1+flare*g*(.35+.75*np.maximum(lob,0))+.045*np.sin(a*4+h*1.3+ph)+.03*np.sin(a*7-h*2.1)
        A=1. if ao is None else ao(P); w=np.clip(P[:,1]/H,0,1)*np.clip(1-Rk/.12,0,1)*.35
        tube(M,P,Rk,n,mat,(1,1,1) if bcol is None else bcol(P,Rk),tile,A,w,shape=fl)
def card(C,p,d,f,s,w,tile,fold=.22,seg=1,curl=0.,flip=False):
    C.append((p,unit(d),f,s,w,tile,fold,seg,curl,flip))
def cards(M,C,cen,crad,ao,H,rng,lod=0,keep=1.,grow=1.,cvar=.10,puff=.6,tint=(1,1,1),flw=1.):
    rec=[]
    for i,(p,d,f,s,w,tile,fold,seg,curl,flip) in enumerate(C):
        if lod and rng.random()>keep: continue
        s=s*grow;w=w*grow; f=unit(f-d*(f@d)); x=np.cross(d,f); V=[];U=[];us=(-1,0,1) if not lod and fold else (-1,1)
        q=p.copy(); dd=d.copy(); rows=[(q.copy(),f.copy())]
        for k in range(seg): 
            dd=unit(dd+np.array([0,-curl,0])/seg); q=q+dd*s/seg; f2=unit(f-dd*(f@dd)); rows.append((q.copy(),f2))
        for k,(q,ff) in enumerate(rows):
            for u in us: V.append(q+x*u*w/2-ff*(abs(u)*fold*w*.5 if not lod else 0)); U.append(((u+1)/2 if not flip else (1-u)/2,(k/seg)))
        V=np.array(V);U=np.array(U); m=len(us); F=[]
        for k in range(seg):
            for j in range(m-1): a=k*m+j; F+=[(a,a+1,a+m),(a+1,a+m+1,a+m)]
        c=cen(V); n=unit(V-c); fn=f if (f@unit(p-cen(p[None])[0]))>-.2 else -f; nn=unit(n*puff+fn*(1-puff)+np.array([0,.18,0])); g=1+rng.normal(0,cvar); hue=rng.normal(0,cvar*.5); A=ao(V)
        M.add(V,nn,U,F,tile,np.clip(np.array(tint)*np.array([g*(1+hue),g,g*(1-hue)]),0,1.6),A,(np.clip(V[:,1]/H,0,1)*.35+.65*(U[:,1]*.75+.25))*flw)
        rec.append(np.r_[p,d,f*(-1 if False else 1),s,w,tile,fold,curl,flip,np.clip(np.array(tint)*np.array([g*(1+hue),g,g*(1-hue)]),0,1.6),A.mean(),nn.reshape(-1,3).mean(0) if np.ndim(nn)>1 else nn,np.clip(p[1]/H,0,1)*.35*flw,flw])
    return np.array(rec,'f4')
@nb.njit(cache=True)
def march(vol,org,vs,P,dirs,sig,step):
    out=np.zeros(len(P)); nx,ny,nz=vol.shape
    for i in range(len(P)):
        s=0.0
        for d in dirs:
            t=step*1.2; o=0.0
            while o<4 and t<9:
                x=int((P[i,0]+d[0]*t-org[0])/vs);y=int((P[i,1]+d[1]*t-org[1])/vs);z=int((P[i,2]+d[2]*t-org[2])/vs)
                if x<0 or y<0 or z<0 or x>=nx or y>=ny or z>=nz: break
                o+=vol[x,y,z]*step*sig; t+=step
            s+=np.exp(-o)
        out[i]=s/len(dirs)
    return out
def fib(n,ymin=0.05):
    i=np.arange(n)+.5; y=ymin+(1-ymin)*i/n; r=np.sqrt(1-y*y); a=i*2.399963; return np.stack([r*np.cos(a),y,r*np.sin(a)],1)
def volume(C,N,par,r,vs,pad=.25,cov=.42):
    """extinction per metre: [...,0] leaves, [...,1] wood"""
    pts=np.concatenate([[p,p+d*s] for p,d,f,s,w,*_ in C]+[N[r>.012]]); lo=pts.min(0)-pad; hi=pts.max(0)+pad; lo[1]=max(lo[1],-.3); n=np.ceil((hi-lo)/vs).astype(int); L=np.zeros(n);W=np.zeros(n)
    rng=np.random.default_rng(0)
    for p,d,f,s,w,tile,*_ in C:
        k=max(8,int(s*w/vs**2*10)); u=rng.random((k,2)); x=np.cross(d,f); q=p+d*(u[:,:1]*s)+x*((u[:,1:]-.5)*w*.85); i=((q-lo)/vs).astype(int); m=((i>=0)&(i<n)).all(1); np.add.at(L,tuple(i[m].T),s*w*cov*.55/k/vs**3)
    for i in range(1,len(N)):
        a,b=N[par[i]],N[i]; R=r[i]; l=np.linalg.norm(b-a); k=max(2,int(l/vs*3)); t=rng.random((k*6,1)); q=a+(b-a)*t+rng.normal(size=(k*6,3))*min(R,.6)*.55; j=((q-lo)/vs).astype(int); m=((j>=0)&(j<n)).all(1); np.add.at(W,tuple(j[m].T),2*R*l/(k*6)/vs**3)
    return lo,L,W
def finish(name,C,N,par,r,mat,H,cen,seed,vs=.2,rmin0=.011,rmin1=.05,tile=1.,flare=.55,keep=.42,grow=1.5,tint=(1,1,1),puff=.62,sig=1.0,cvar=.09,trans=1.,bcol=None,s0=None,cov=.42):
    rng=np.random.default_rng(seed); lo,L,W=volume(C,N,par,r,vs,cov=cov); vol=gaussian_filter(L,.7)+gaussian_filter(np.minimum(W,12),.4); D=fib(28); D0=np.r_[fib(20,-.2)]
    ao=lambda P:np.clip(.10+1.0*march(vol,lo,vs,np.asarray(P,float),D0,sig,vs*1.5),0,1)
    side0=s0 or (lambda R:14 if R>.2 else 9 if R>.09 else 6 if R>.035 else 4 if R>.02 else 3); side1=lambda R:8 if R>.2 else 5 if R>.09 else 3
    M=Mesh(); wood(M,N,par,r,mat,rmin0,side0,tile,flare,.018,seed,ao,H,bcol); nw=len(np.concatenate(M.f)); CI=cards(M,C,cen,1,ao,H,rng,0,cvar=cvar,puff=puff,tint=tint)
    M1=Mesh(); wood(M1,N,par,r,mat,rmin1,side1,tile,flare*.8,.06,seed,ao,H,bcol); rng=np.random.default_rng(seed+1); cards(M1,C,cen,1,ao,H,rng,1,keep,grow,cvar=cvar,puff=puff,tint=tint)
    a,b=fixn(M.done()),fixn(M1.done()); print('%-9s H %.1f nodes %d cards %d | lod0 %d tris (wood %d) | lod1 %d tris | vol %s'%(name,a['v'][:,1].max(),len(N),len(C),len(a['f']),nw,len(b['f']),L.shape),flush=True)
    return dict(name=name,cards=CI,lod0=a,lod1=b,lo=lo,L=L.astype('f4'),W=W.astype('f4'),vs=vs,trunk=float(r[0]),skel=(N,par,r) if name=='oak' else None)
def fixn(m): m['n']=unit(m['n']); return m
def trunkline(rng,h,lean=.05,D=.32,wob=.03):
    p=np.zeros(3); d=unit(np.array([rng.normal(0,lean),1,rng.normal(0,lean)])); out=[p]
    while out[-1][1]<h: d=unit(d+rng.normal(0,wob,3)+[0,.02,0]); out.append(out[-1]+d*D)
    return out
def clusters(rng,N,par,r,ch,cen,rmax,prob,size,tile,up=.25,out=.55,spread=.5,both=True,hang=0.,wr=1.):
    C=[]; idx=np.where(r<rmax)[0]
    for i in idx:
        if par[i]<0: continue
        g=unit(N[i]-N[par[i]]); o=unit(N[i]-cen(N[i][None])[0]); k=prob*(1.9 if ch[i]==0 else 1); k=int(k)+(rng.random()<k%1)
        for q in range(k):
            d=unit(g*.6+o*out+np.array([0,up-hang,0])+rng.normal(0,spread,3)); f=unit(o*.5+np.array([0,.7,0])+rng.normal(0,.55,3)); s=size*rng.uniform(.75,1.25); card(C,N[i]-d*s*.12,d,f,s,s*wr,tile[rng.integers(len(tile))] if isinstance(tile,(list,tuple)) else tile,fold=rng.uniform(.1,.4),flip=rng.random()<.5)
    return C
def centre_fn(L):
    """normal centre: the nearest crown lobe, so that every lobe reads as a round mass"""
    c=np.array([x[0] for x in L]); r=np.array([np.mean(x[1]) for x in L])
    def f(P):
        P=np.asarray(P,float).reshape(-1,3); d=np.linalg.norm(P[:,None]-c[None],axis=2)/r[None]; w=np.exp(-d*3.2); w/=w.sum(1,keepdims=True); q=w@c; q[:,1]-=.25*r.mean(); return q
    return f
def broadleaf(name,seed,H,trunk_h,lobes,rt,mat,tile,size,npts=1500,D=.34,dk=.8,prob=1.0,rmax=.022,keep=.42,grow=1.5,wr=1.,vs=.2,tint=(1,1,1),up=.25,hang=0.,flare=.55,lean=.05,trop=(0,.1,0),bt=1.,e=2.3,puff=.62,wob=.18,bcol=None,cvar=.09,limb=None):
    rng=np.random.default_rng(seed); vol=np.array([np.prod(l[1]) for l in lobes]); w=vol/vol.sum(); A=np.concatenate([ell(rng,max(10,int(npts*k)),l[0],l[1]) for l,k in zip(lobes,w)]); A=A[A[:,1]>trunk_h*.7]
    tl=trunkline(rng,trunk_h,lean,D); pr=None
    if limb is not None:
        i=int(np.argmin([abs(q[1]-limb[0][1]) for q in tl])); pr=[-1]+list(range(len(tl)-1)); last=i
        for q in limb[1:]: tl.append(np.array(q,float)+[tl[i][0],0,tl[i][2]]); pr.append(last); last=len(tl)-1
    N,par=colonise(rng,tl,A,D,dk=dk,trop=trop,wob=wob,par=pr); r,ch=radii(N,par,rt,e=e); cen=centre_fn(lobes)
    if limb is not None: a0=len(tl)-len(limb)+1; r[a0:len(tl)]=np.minimum(r[a0:len(tl)],np.linspace(.23,.085,len(limb)-1)); r[:a0]=np.maximum(r[:a0],np.linspace(rt,rt*.80,a0))
    C=clusters(rng,N,par,r,ch,cen,rmax,prob,size,tile,up,hang=hang,wr=wr); return finish(name,C,N,par,r,mat,H,cen,seed,vs,keep=keep,grow=grow,tint=tint,flare=flare,tile=bt,puff=puff,bcol=bcol,cvar=cvar)
def lob(rng,n,c,R,r,yq=.8):
    out=[(np.array(c,float),np.array(R)*.62)]
    for i in range(n):
        a=i*2.4+rng.uniform(-.3,.3); h=rng.uniform(-.55,.85); k=np.sqrt(max(0,1-h*h))*rng.uniform(.62,.80); out.append((np.array(c)+np.array([np.cos(a)*k*R[0],h*R[1]*.72,np.sin(a)*k*R[2]]),np.array([r,r*yq,r])*rng.uniform(.75,1.2)))
    return out
def oak(): 
    rng=np.random.default_rng(3); a=2.2; u=np.array([np.cos(a),0,np.sin(a)]); t=np.linspace(0,1,13); limb=[u*(6.2*q)+np.array([0,2.75+1.55*np.sin(q*1.7)+.12*np.sin(q*9),0])+np.array([-u[2],0,u[0]])*.30*np.sin(q*5) for q in t]
    return broadleaf('oak',3,15,5.2,lob(rng,15,(0,9.2,0),(8.0,5.4,8.0),3.3,.72)+[(u*7.2+[0,5.6,0],np.array([2.3,1.5,2.3])),(u*5.6+[0,6.4,0],np.array([2.0,1.3,2.0]))],.62,BARK_OAK,F_OAK,.98,2600,.42,.90,1.55,.026,vs=.25,flare=.75,up=.2,trop=(0,.02,0),wob=.26,e=2.15,limb=limb)
def maple(): 
    rng=np.random.default_rng(5); return broadleaf('maple',5,12.5,2.9,lob(rng,13,(0,7.9,0),(4.6,4.7,4.6),2.3,.85),.30,BARK_OAK,[F_MAPLE,F_MAPLE2],.90,2300,.34,.68,1.15)
def beech():
    rng=np.random.default_rng(8); return broadleaf('beech',8,16,4.2,lob(rng,13,(0,10.4,0),(4.6,6.1,4.6),2.4,.9),.34,BARK_OAK,[F_BEECH,F_BEECH,F_HAZEL],.95,2500,.36,.72,1.15,tint=(1.02,1,.95))
def birch(seed=11,H=14.,name='birch'):
    rng=np.random.default_rng(seed); L=[]; 
    for i in range(13): y=H*(.36+.60*i/12); R=H*.155*np.sin(np.pi*min(1,.18+.80*(1-i/12)))**.8+.25; a=i*2.4; L.append((np.array([np.cos(a)*R*.55,y,np.sin(a)*R*.55]),np.array([R*.85,H*.075,R*.85])))
    tr=trunkline(rng,H*.93,.045,.34,.022); A=np.concatenate([ell(rng,90,c,r) for c,r in L]); N,par=colonise(rng,tr,A,.32,di=2.6,dk=.62,trop=(0,.12,0),wob=.16)
    r,ch=radii(N,par,.15,.006,2.6); h=N[:,1]; k=np.arange(len(N))<len(tr); r[k]=np.maximum(.15*(1-h[k]/H*.93)**.85,.012); r[~k]=np.minimum(r[~k],.045); cen=centre_fn(L); C=clusters(rng,N,par,r,ch,cen,.018,.95,.80,F_BIRCH,up=0,out=.5,hang=.62,spread=.35,wr=1.05)
    bc=lambda P,R:np.where((R>.03)[:,None],np.array([1.,1,1])*(1-.5*np.exp(-np.clip(P[:,1:2],0,9)/.5)),np.array([.42,.33,.30]))
    return finish(name,C,N,par,r,BARK_BIRCH,H,cen,seed,.2,keep=.42,grow=1.5,flare=.30,tile=.8,puff=.55,cvar=.10,bcol=bc)
def cherry():
    rng=np.random.default_rng(14); return broadleaf('cherry',14,6.6,1.5,lob(rng,10,(0,4.3,0),(3.5,1.9,3.5),1.35,.75),.19,BARK_OAK,F_CHERRY,.82,1250,.28,.60,1.35,.020,trop=(0,.05,0),wob=.24,flare=.5,cvar=.05,keep=.5,grow=1.4,vs=.18)
def willow():
    rng=np.random.default_rng(17); H=11.; L=lob(rng,9,(0,7.4,0),(4.6,2.6,4.6),2.0,.8); A=np.concatenate([ell(rng,130,c,r) for c,r in L]); N,par=colonise(rng,trunkline(rng,2.6,.10,.36,.05),A,.36,dk=.85,trop=(0,.05,0),wob=.22); r,ch=radii(N,par,.46,.008,2.2); cen=centre_fn(L); C=[]
    for i in np.where(r<.028)[0]:
        if par[i]<0 or rng.random()>.62: continue
        o=N[i]*[1,0,1]; o=unit(o+rng.normal(0,.3,3)*[1,0,1]); p=N[i].copy(); w=rng.uniform(.75,1.05); f=unit(o+rng.normal(0,.5,3)*[1,.1,1]); q=p; n=rng.integers(1,4); d=unit(o*.65+np.array([0,-.35,0]))
        for k in range(n):
            if q[1]<.75: break
            s=min(rng.uniform(1.25,1.55),max(q[1]-.35,.5)); card(C,q,d,f,s,w,F_WILLOW,.12,2,.9 if k==0 else .15,rng.random()<.5); d2=unit(unit(d+np.array([0,-(.9 if k==0 else .15)/2,0]))+np.array([0,-(.9 if k==0 else .15)/2,0])); q=q+unit(d+np.array([0,-(.9 if k==0 else .15)/2,0]))*s/2+d2*s/2; d=unit(d2*.5+np.array([0,-1,0])); w*=.97
    return finish('willow',C,N,par,r,BARK_OAK,H,cen,17,.22,keep=.60,grow=1.22,flare=.7,puff=.45,cvar=.10,cov=.26)
def spruce(seed,H,R,name,dens=1.):
    rng=np.random.default_rng(seed); tr=trunkline(rng,H*.985,.012,.4,.006); N=[p for p in tr]; par=[-1]+list(range(len(tr)-1)); rad=[.016*H*.75*max(0,1-p[1]/H)**.9+.012 for p in tr]; C=[]; y=H*.045+.55 if H<6 else 1.75 if H<16 else 2.3; tr=np.array(tr); az=0
    while y<H*.985:
        t=(y-.5)/(H-.5); l=R*(1-t)**.82*(.55+.45*ss(0,.10,t))+.16; nb_=int((6 if t<.75 else 5)*dens)
        for b in range(nb_):
            a=az+b*2*np.pi/nb_+rng.normal(0,.16); L=l*rng.uniform(.78,1.10); pitch=(-.30+1.05*t**1.4)+rng.normal(0,.06); base=np.array([np.interp(y,tr[:,1],tr[:,0]),y+rng.uniform(-.10,.10),np.interp(y,tr[:,1],tr[:,2])]); o=np.array([np.cos(a),0,np.sin(a)]); n=max(2,int(L/.42)); prev=int(np.argmin(np.abs(tr[:,1]-base[1]))); p=base.copy(); sd=np.array([-o[2],0,o[0]]); pts=[p.copy()]
            for k in range(n):
                q=(k+1)/n; ang=pitch+.42*q**2*(1-t); p=p+(o*np.cos(ang)+np.array([0,1,0])*np.sin(ang))*L/n; N.append(p.copy());par.append(prev);prev=len(N)-1; rad.append(max(.005,(.008+.0065*L)*(1-q)+.004)); pts.append(p.copy())
            pts=np.array(pts); m=max(1,int(L/.36)); up=np.array([0,1.,0])
            for k in range(m):
                q=(k+.45)/m; pp=np.array([np.interp(q*n,np.arange(n+1),pts[:,c]) for c in range(3)]); dr=unit(pts[-1]-pts[0]); w=(.62+.55*(1-t))*(1-.35*q)*min(1.,L/.8+.25)
                for s in ((-1,1) if m>1 else (0,)):
                    d=unit(dr*(.62+.5*q)+sd*s*.80+up*(-.16+rng.normal(0,.10))); ln=min(1.05,L*.62)*(1-.30*q)*rng.uniform(.85,1.15)*(.7+.3*(1-t))+.10; card(C,pp,d,unit(up+sd*s*.25+rng.normal(0,.16,3)),ln,ln*.86,F_SPRUCE,rng.uniform(.10,.30),1,0,rng.random()<.5)
            ln=min(1.05,L*.55)+.15; card(C,pts[-1]-dr*ln*.62,unit(dr+up*.05),unit(up+rng.normal(0,.12,3)),ln,ln*.8,F_SPRUCE,.2)
            if t<.8 and rng.random()<.75: q=rng.uniform(.25,.8); pp=pts[0]+(pts[-1]-pts[0])*q; card(C,pp,unit(dr*.5-up*.75+rng.normal(0,.2,3)),unit(sd+rng.normal(0,.4,3)),.62,.55,F_SPRUCE,.1)
        az+=1.1+rng.uniform(-.2,.2); y+=(.36+.024*H*(1-t))*rng.uniform(.85,1.15)*(.60+.40*(1-t))
    for k in range(4): a=k*1.57; card(C,tr[-1]-[0,.55,0],unit(np.array([np.cos(a)*.18,1,np.sin(a)*.18])),unit(np.array([-np.sin(a),0,np.cos(a)])),.8,.42,F_SPRUCE,.05)
    N=np.array(N);par=np.array(par);rad=np.array(rad)
    def cen(P): P=np.asarray(P,float).reshape(-1,3); y=P[:,1]; ax=np.c_[np.interp(y,tr[:,1],tr[:,0]),y-.55*np.hypot(P[:,0],P[:,2])-.15,np.interp(y,tr[:,1],tr[:,2])]; return ax
    return finish(name,C,N,par,rad,BARK_PINE,H,cen,seed,.2,rmin0=.012,rmin1=.06,flare=.45,keep=.42,grow=1.55,puff=.55,sig=.9,cvar=.09,tile=.9)
def pine():
    rng=np.random.default_rng(23); H=17.; L=[]; 
    for i in range(11): a=i*2.4; y=9.6+6.6*(i/10)**.8; k=2.5*np.sin(np.pi*(.25+.7*(1-i/10)))+.2; L.append((np.array([np.cos(a)*k,y,np.sin(a)*k]),np.array([1.75,.85,1.75])*rng.uniform(.8,1.25)))
    L.append((np.array([0,16.3,0]),np.array([1.3,.8,1.3]))); tr=trunkline(rng,14.4,.05,.4,.030); A=np.concatenate([ell(rng,70,c,r) for c,r in L]); N,par=colonise(rng,tr,A,.38,di=2.9,dk=.72,trop=(0,.02,0),wob=.24); r,ch=radii(N,par,.27,.009,2.3); k=np.arange(len(N))<len(tr); r[k]=np.maximum(.27*(1-N[k][:,1]/H*.88)**.8,r[k]*.9); cen=centre_fn(L); C=clusters(rng,N,par,r,ch,cen,.028,2.6,.86,F_PINE,up=.50,out=.45,spread=.75)
    bc=lambda P,R:np.array([1,1,1.])*(1-ss(5,9,P[:,1])[:,None])+np.array([1.45,1.10,.80])*ss(5,9,P[:,1])[:,None]
    return finish('pine',C,N,par,r,BARK_PINE,H,cen,23,.2,flare=.4,keep=.45,grow=1.45,puff=.58,tile=.9,bcol=bc)
def bush(seed,name,H,R,tile,size,npts=420,tint=(1,1,1),flower=None,prob=1.15):
    rng=np.random.default_rng(seed); L=lob(rng,7,(0,H*.52,0),(R,H*.50,R),R*.52,.85); A=np.concatenate([ell(rng,npts//8,c,r,.2) for c,r in L]); A=A[A[:,1]>.12]; base=[np.array([0,-.1,0])]; N,par=colonise(rng,base+[np.array([0,.08,0])],A,.17,di=2.5,dk=.34,trop=(0,.05,0),wob=.26); r,ch=radii(N,par,.045,.005,2.2); cen=centre_fn(L); C=clusters(rng,N,par,r,ch,cen,.012,prob,size,tile,up=.2,out=.6)
    if flower:
        k=[i for i in np.where((r<.008)&(ch==0))[0] if N[i][1]>H*.3]; 
        for i in k:
            o=unit(N[i]-cen(N[i][None])[0]); card(C,N[i]+o*.04,unit(o+rng.normal(0,.5,3)),unit(o+rng.normal(0,.4,3)),flower*rng.uniform(.8,1.2),flower,F_CHERRY,.3)
    return finish(name,C,N,par,r,BARK_OAK,H,cen,seed,.14,rmin0=.007,rmin1=.03,flare=0,keep=.5,grow=1.35,tint=tint,cvar=.09)
MAKE=dict(oak=oak,maple=maple,beech=beech,birch=birch,birch2=lambda:birch(31,10.5,'birch2'),cherry=cherry,willow=willow,spruce=lambda:spruce(41,19,3.1,'spruce'),spruce2=lambda:spruce(43,13,2.6,'spruce2'),sapling=lambda:spruce(47,4.2,1.25,'sapling',.9),pine=pine,
  bush=lambda:bush(51,'bush',1.75,1.15,F_HAZEL,.50,620,prob=1.5),bush2=lambda:bush(53,'bush2',1.25,1.0,F_BEECH,.40,620,prob=1.6))
if __name__=='__main__':
    import pickle
    for n in sys.argv[1:]: pickle.dump(MAKE[n](),open('build/t_%s.pkl'%n,'wb'))
