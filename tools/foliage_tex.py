"""Leaf, needle, frond and blade sheets for the foliage atlas, modelled leaf by leaf and rasterised."""
import numpy as np, sys, pickle
from PIL import Image
from raster import *; from noise import fbm, ss
S=256
def grid():
    v,u=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S*2-1,indexing='ij'); return u,v
def veins(u,v,n,ang,w=.012,mid=.02):
    a=np.abs(u); q=(v-a*ang)*n; d=np.abs(q-np.round(q))/n; m=np.exp(-(a/mid)**2)*1.0; s=np.exp(-(d/w)**2)*(1-.6*a); return np.clip(np.maximum(m,s*.75),0,1)
_L=np.load('build/leaves.npz'); _t=lambda i:np.dstack([_L['A'][i],_L['N'][i][...,2:]]).reshape(S,2,S,2,4).mean((1,3))
def petal_img():
    u,v=grid(); w=np.sin(np.clip(v,0,1)**.8*np.pi)**.6*.95; A=(np.abs(u)<w)&~((v>.93)&(np.abs(u)<.12)); c=np.stack([.96-.05*v*0,.70+.22*v,.79+.15*v],-1); c*=1-.06*np.abs(np.sin(u*22+3*v))[...,None]*(1-v)[...,None]; return np.dstack([np.clip(c,0,1),A.astype(float)])
from leaves import LI
KIND=['maple','oak','birch','hazel','willow','cherry','pinna','beech']; TEX=np.stack([_t(LI[k]) for k in KIND]+[petal_img()]); TI={k:i for i,k in enumerate(KIND+['petal'])}
def strip(length,width,seg=5,fold=.35,curl=.5,twist=0,sides=2):
    """leaf in local frame: grows along +y, faces +z"""
    V=[];N=[];U=[]; t=np.linspace(0,1,seg+1); us=np.linspace(-1,1,sides+1)
    ang=curl*t; y=np.r_[0,np.cumsum(np.cos((ang[1:]+ang[:-1])/2)/seg)]*length; z=-np.r_[0,np.cumsum(np.sin((ang[1:]+ang[:-1])/2)/seg)]*length
    P=np.zeros((seg+1,sides+1,3)); 
    for i in range(seg+1):
        c,s=np.cos(twist*t[i]),np.sin(twist*t[i])
        for j,u in enumerate(us): x=u*width/2; w=abs(u)*width/2*fold; P[i,j]=(x*c-w*s,y[i]+0,z[i]+w*c+x*s)
    du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-12
    UVg=np.stack(np.broadcast_arrays((us[None]+1)/2,t[:,None]),-1); F=[]
    for i in range(seg):
        for j in range(sides): F+=[((i,j),(i,j+1),(i+1,j)),((i,j+1),(i+1,j+1),(i+1,j))]
    F=np.array(F); return P[F[...,0],F[...,1]],n[F[...,0],F[...,1]],UVg[F[...,0],F[...,1]]
def frame(dirv,facing,roll=0):
    y=np.asarray(dirv,float); y=y/np.linalg.norm(y); z=np.asarray(facing,float); z=z-y*(z@y); z/=np.linalg.norm(z)+1e-9; x=np.cross(y,z); R=np.stack([x,y,z],1); c,s=np.cos(roll),np.sin(roll); return R@np.array([[c,0,s],[0,1,0],[-s,0,c]])
class Sheet:
    def __init__(s,size=512,sscale=3): s.C=Canvas(size,sscale); s.L=[]; s.W=[]; s.v=[];s.n=[];s.u=[];s.t=[];s.c=[]
    def add(s,tris,R,p,tex,tint):
        V,N,U=tris; s.v.append(V@R.T+np.asarray(p)); s.n.append(N@R.T); s.u.append(U); s.t.append(np.full(len(V),TI[tex] if tex else -1)); s.c.append(np.tile(np.asarray(tint,float),(len(V),1)))
    def leaf(s,L,W,seg,fold,curl,twist,R,p,kind,tint,lay=None):
        """a leaf for the picture, and the same leaf kept as geometry for close by"""
        s.add(strip(L,W,seg,fold,curl,twist),R,p,kind,tint); s.L.append((np.asarray(R),np.asarray(p,float),L,W,fold,curl,twist,lay or kind,np.asarray(tint,float)))
    def twig(s,p,r0,r1,col=(.36,.29,.20),keep=True):
        p=np.asarray(p,float); keep and s.W.append((p.copy(),r0,r1,np.asarray(col,float))); q=np.gradient(p,axis=0); q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9; side=np.cross(q,[0,0,1.]); side/=np.linalg.norm(side,axis=1,keepdims=True)+1e-9; r=np.linspace(r0,r1,len(p))[:,None]
        for i in range(len(p)-1):
            for a,b in ((-1,0),(0,1)):
                f=lambda k,w:(p[k]+side[k]*r[k]*w+np.array([0,0,1.])*r[k]*(1-abs(w))); g=lambda w:side[i]*w*.9+np.array([0,0,1-.6*abs(w)])
                s.v.append(np.array([[f(i,a),f(i,b),f(i+1,a)],[f(i,b),f(i+1,b),f(i+1,a)]])); s.n.append(np.array([[g(a),g(b),g(a)],[g(b),g(b),g(a)]])); s.u.append(np.zeros((2,3,2))); s.t.append(np.full(2,-1)); s.c.append(np.tile(np.array(col),(2,1)))
    def done(s,k=1.0):
        s.k=k
        V=np.concatenate(s.v).copy(); N=np.concatenate(s.n).copy(); V[...,0]=(V[...,0]-.5)*k+.5; V[...,1]*=k; V[...,1]=1-V[...,1]; N[...,1]*=-1
        s.C.draw(V,N,np.concatenate(s.u),np.concatenate(s.t),np.concatenate(s.c),.6,TEX); a,n,z,c,r=s.C.down(); n[...,1]*=-1  # normal y up in the sheet
        return a,n,c,s
def broad(kind,seed,nl,size,spread=.95,col=(1,1,1),var=.18,droop=.25,twigc=(.36,.29,.20),levels=5,width=.8,gap=.30):
    rng=np.random.default_rng(seed); S_=Sheet(); base=np.array([.5,.02,0.])
    tw=[]; main=[base+np.array([.03*np.sin(i*1.3+seed),i*.085,.0]) for i in range(10)]; tw.append(np.array(main)); 
    for i in range(2,9):
        for sd in ((-1,1) if rng.random()<.75 else (rng.choice([-1,1]),)):
            a=sd*rng.uniform(.5,1.15); L=rng.uniform(.20,.40)*(1.15-.55*abs(i/9-.45))*spread; n=6; p=[main[i]]; 
            for k in range(n): a2=a*(1+.12*k/n); p.append(p[-1]+np.array([np.sin(a2),np.cos(a2)*(1-.25*droop*k),rng.uniform(-.1,.12)])*L/n)
            tw.append(np.array(p))
    for q in tw[1:]: # side shoots of the longer shoots
        if np.linalg.norm(q[-1]-q[0])>.17:
            for i in((2,4) if rng.random()<.8 else (3,)):
                d=q[i+1]-q[i]; d/=np.linalg.norm(d); a=rng.choice([-1,1])*rng.uniform(.6,1.1); d2=np.array([d[0]*np.cos(a)+d[1]*np.sin(a),-d[0]*np.sin(a)+d[1]*np.cos(a),rng.uniform(-.2,.35)]); L=rng.uniform(.08,.17); tw.append(np.array([q[i]+d2*L*k/3+np.array([0,-.004*k*k*droop,0]) for k in range(4)]))
    for q in tw: S_.twig(q-[0,0,.03],.0075 if q is tw[0] else .0045,.002,twigc)
    pts=[]
    for q in tw:
        L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum(); m=max(2,int(L/(size*gap)))
        for k in range(m+1):
            t=k/m; f=t*(len(q)-1); i=min(int(f),len(q)-2); 
            if q is tw[0] and t<.12: continue
            pts.append((q[i]+(q[i+1]-q[i])*(f-i),q[i+1]-q[i],k,t))
    rng.shuffle(pts) if False else None; idx=rng.permutation(len(pts))[:nl]
    for j in idx:
        p,d,k,t=pts[j]; d=d/np.linalg.norm(d); sd=1 if k%2 else -1; a=sd*rng.uniform(.5,1.25)*(1-.8*(t>.97)); c,s=np.cos(a),np.sin(a); dv=np.array([d[0]*c+d[1]*s,-d[0]*s+d[1]*c-droop*rng.uniform(0,1),rng.uniform(-.35,.45)])
        L=size*rng.uniform(.75,1.2); fac=np.array([rng.normal(0,.42),rng.normal(.15,.42),1]); 
        tint=np.array(col)*(1+rng.normal(0,var))*np.array([1+rng.normal(0,.035),1,1+rng.normal(0,.05)])
        S_.leaf(L,L*width,5,rng.uniform(.1,.5),rng.uniform(-.2,.9),rng.uniform(-.4,.4),frame(dv,fac),p+np.array([0,0,rng.uniform(0,.16)]),kind,np.clip(tint,0,1.6))
    return S_.done(.93)
def willow(seed):
    rng=np.random.default_rng(seed); S_=Sheet()
    for k in range(9):
        x=.09+.82*(k+.5)/9+rng.uniform(-.03,.03); L=rng.uniform(.72,.97); n=16; ph=rng.uniform(0,6); q=np.array([[x+.022*np.sin(i*.42+ph)+.0*i,.995-L*i/n,rng.uniform(0,.05)] for i in range(n+1)]); S_.twig(q,.0045,.0015,(.50,.47,.22))
        for i in range(1,n+1):
            for sd in(-1,1):
                l=rng.uniform(.065,.105); a=sd*rng.uniform(.25,.75); S_.leaf(l,l*.20,4,.25,rng.uniform(-.2,.7),rng.uniform(-.5,.5),frame((np.sin(a),-np.cos(a),rng.uniform(-.2,.4)),(rng.normal(0,.5),rng.normal(0,.4),1)),q[i]+[0,0,rng.uniform(0,.06)],'willow',np.clip(np.array([1,1,1])*(1+rng.normal(0,.16)),0,1.5))
    return S_.done()
def blossom(seed):
    rng=np.random.default_rng(seed); S_=Sheet(); base=np.array([.5,.02,0]); tw=[np.array([base+[.05*np.sin(i*.9),i*.088,0] for i in range(11)])]
    for i in range(1,10):
        for sd in(-1,1):
            a=sd*rng.uniform(.6,1.2);L=rng.uniform(.20,.46)*(1.1-.35*i/10); tw.append(np.array([tw[0][i]+np.array([np.sin(a),np.cos(a),0])*L*k/5 for k in range(6)]))
    for q in tw: S_.twig(q-[0,0,.03],.008 if q is tw[0] else .005,.0025,(.30,.21,.19))
    for q in tw:
        for k in (range(2,len(q),2) if q is tw[0] else sorted({len(q)-1,rng.integers(2,len(q)-1)})):
            for r in range(rng.integers(5,8)):
                c=q[k]+np.array([rng.normal(0,.030),rng.normal(0,.030),rng.uniform(0,.10)]); ax=np.array([rng.normal(0,.60),rng.normal(0,.60),1.]); sz=rng.uniform(.030,.041); r0=rng.uniform(0,6); t=rng.uniform(.86,1.04); R0=frame((np.cos(r0),np.sin(r0),0),ax); pk=rng.uniform(0,1)
                S_.L.append((R0,c,sz*2.0,sz*2.0,0,0,0,'flower',np.array([1,.93+.07*pk,.96+.04*pk])*t))
                for m in range(5):
                    a=m*2*np.pi/5; d=R0@np.array([np.sin(a),np.cos(a),.25]); S_.add(strip(sz,sz*.92,4,.12,-.5),frame(d,R0[:,2]),c,'petal',np.array([1,.93+.07*pk,.96+.04*pk])*t)
                for m in range(5):
                    a=rng.uniform(0,6.28); q2=c+R0@np.array([np.cos(a)*.012,np.sin(a)*.012,.012]); S_.add(strip(.007,.007,1,0,0,0,1),frame((0,1,0),(0,0,1)),q2,None,(.95,.75,.30))
    for j in range(26):
        q=tw[rng.integers(len(tw))]; p=q[rng.integers(1,len(q))]; a=rng.uniform(-1.4,1.4); l=rng.uniform(.06,.10); S_.leaf(l,l*.55,4,.3,.4,0,frame((np.sin(a),np.cos(a),.3),(rng.normal(0,.4),rng.normal(0,.4),1)),p+[0,0,rng.uniform(0,.08)],'cherry',np.array([1.05,.95,.8]))
    return S_.done()
def needles(seed,pine=False):
    rng=np.random.default_rng(seed); S_=Sheet()
    if not pine: # a flat spray: a leader, side shoots close together, and shoots on those
        n=20; main=np.array([[.5+.018*np.sin(i*.45),i*.965/n,.02*np.sin(i*.3)] for i in range(n+1)]); tw=[main]; bend=lambda P,d,L,m,c:np.array([P+np.array([d[0]*L*k/m,d[1]*L*k/m+c*(k/m)**2*L,d[2]*L*k/m-.10*L*(k/m)**2]) for k in range(m+1)])
        for i in range(1,n+1):
            t=i/n; sd=1 if i%2 else -1
            for s2 in((sd,-sd) if rng.random()<.80 else (sd,)):
                a=s2*(rng.uniform(.72,1.10)-.25*t); L=(.43*(1-t)**.85*ss(-.12,.20,t)+.055)*rng.uniform(.74,1.10); br=bend(main[i]-[0,rng.uniform(0,.03),0],np.array([np.sin(a),np.cos(a),rng.uniform(-.14,.14)]),L,6,.10); tw.append(br)
                for q in range(1,6):
                    if L*q/6<.05 or rng.random()<.18: continue
                    b=a+rng.choice([-1,1])*rng.uniform(.50,.85); l2=min(.15,L*(1-q/6.6)*.62+.03)*rng.uniform(.7,1.1); tw.append(bend(br[q],np.array([np.sin(b),np.cos(b),rng.uniform(-.25,.25)]),l2,3,.12))
        for q in tw:
            S_.S=getattr(S_,'S',[]); S_.S.append((np.asarray(q),'spray',.050)); S_.twig(q-[0,0,.01],.006 if q is main else .0038,.0022,(.40,.30,.19)); L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum(); m=int(L/.0050)
            for k in range(m):
                t=k/m; f=t*(len(q)-1); i=min(int(f),len(q)-2); p=q[i]+(q[i+1]-q[i])*(f-i); d=q[i+1]-q[i]; d=d/np.linalg.norm(d)
                for sd in(-1,1,0):
                    a=sd*rng.uniform(.65,1.05)+rng.normal(0,.12)*(sd==0)*3; c,s=np.cos(a),np.sin(a); dv=np.array([d[0]*c+d[1]*s,-d[0]*s+d[1]*c,rng.uniform(.0,.5)+(sd==0)*.8]); l=rng.uniform(.018,.025); tip=ss(.75,1,t); g=np.array([.155,.29,.135])*(1+rng.normal(0,.16))+tip*np.array([.13,.17,.03])
                    S_.add(strip(l,.0046,1,.6,.2,0,2),frame(dv,(rng.normal(0,.4),rng.normal(0,.4),1)),p+[0,0,rng.uniform(0,.02)],None,np.clip(g,0,1))
    else:
        for k in range(15):
            a=rng.uniform(-1.15,1.15); L=rng.uniform(.25,.62); b=np.array([.5,.05,0]); e=b+np.array([np.sin(a)*L*.85,np.cos(a)*L*1.15+.08,0]); q=np.array([b+(e-b)*i/6+[0,.02*np.sin(i),0] for i in range(7)]); S_.S=getattr(S_,'S',[]); S_.S.append((np.asarray(q),'tuft',.30)); S_.twig(q-[0,0,.05],.006,.003,(.33,.25,.17)); d=(e-b)/np.linalg.norm(e-b)
            for j in range(210):
                t=rng.uniform(.30,1.0); p=b+(e-b)*t; f=rng.normal(0,.62); c,s=np.cos(f),np.sin(f); dv=np.array([d[0]*c+d[1]*s,-d[0]*s+d[1]*c+.15,rng.uniform(-.1,.9)]); l=rng.uniform(.10,.165); g=np.array([.215,.345,.155])*(1+rng.normal(0,.17)); S_.add(strip(l,.0046,2,.5,rng.uniform(-.3,.5),0,2),frame(dv,(rng.normal(0,.5),rng.normal(0,.5),1)),p+[0,0,rng.uniform(0,.08)],None,np.clip(g,0,1))
    return S_.done()
def fern(seed):
    """a whole frond: side leaflets shrink towards the tip and the foot, and hang a little"""
    rng=np.random.default_rng(seed); S_=Sheet(); n=25; main=np.array([[.5+.02*np.sin(i*.12),.01+.965*i/n,.02*np.sin(i/n*3)] for i in range(n+1)]); S_.twig(main,.0085,.002,(.43,.45,.20))
    for i in range(4,n+1):
        t=i/n; L=max(.05,.485*np.sin(np.pi*min(1,(t*.76+.20)))**.85*(1.03-t*.82))
        for sd in(-1,1):
            a=sd*(1.34-.50*t)+rng.normal(0,.04); l=L*rng.uniform(.92,1.05); S_.leaf(l,max(.022,l*.215)*2*.93,6,.22,rng.uniform(.10,.45),sd*rng.uniform(-.1,.25),frame((np.sin(a),np.cos(a),.05),(rng.normal(0,.12),rng.normal(.05,.12),1)),main[i]+[0,.012*(sd>0),0],'pinna',np.array([1,1,1])*(1+rng.normal(0,.06))*(1.12-.18*(1-t)))
    if n: S_.leaf(.07,.03,3,.2,.1,0,frame((0,1,0),(0,0,1)),main[-1]-[0,.01,0],'pinna',np.array([1.1,1.1,1.05]))
    return S_.done()
def grassclump(seed,kind='grass'):
    rng=np.random.default_rng(seed); S_=Sheet(); 
    if kind=='grass':
        for k in range(95):
            x=np.clip(rng.normal(.5,.12),.18,.82); L=rng.uniform(.35,.98)*(1-.55*abs(x-.5)); a=(x-.5)*1.0+rng.normal(0,.13); w=rng.uniform(.013,.021); g=np.array([.33,.47,.15])*(1+rng.normal(0,.16)); 
            if rng.random()<.12: g=np.array([.62,.56,.32])*rng.uniform(.8,1.1)
            m=8;p=np.array([x,.0,rng.uniform(0,.1)]);q=[p];b=a*.35
            for i in range(m): p=p+np.array([np.sin(b),np.cos(b),.02])*L/m; q.append(p); b+=a*.16*(1+i*.12)
            q=np.array(q); d=np.gradient(q,axis=0); side=np.stack([d[:,1],-d[:,0],0*d[:,0]],1); side/=np.linalg.norm(side,axis=1,keepdims=True); W=w*np.linspace(1,.05,m+1)[:,None]**.8
            for i in range(m):
                a0,b0,c0,d0=q[i]-side[i]*W[i]/2,q[i]+side[i]*W[i]/2,q[i+1]-side[i+1]*W[i+1]/2,q[i+1]+side[i+1]*W[i+1]/2; nn=[side[i]*-.5+[0,.2,1],side[i]*.5+[0,.2,1]]
                S_.v.append(np.array([[a0,b0,c0],[b0,d0,c0]])); S_.n.append(np.array([[nn[0],nn[1],nn[0]],[nn[1],nn[1],nn[0]]])); S_.u.append(np.zeros((2,3,2))); S_.t.append(np.full(2,-1)); sh=.55+.6*(i/m); S_.c.append(np.tile(np.clip(g*sh,0,1),(2,1)))
    return S_.done()
def grade(a):
    l=a.mean(-1,keepdims=True); g=np.clip((a[...,1:2]-np.maximum(a[...,:1],a[...,2:]))*3,0,1); return np.clip(a+(l+(a-l)*.80+np.array([.025,-.012,0])-a)*g,0,1)
if __name__=='__main__':
    T=512; tiles=[lambda:broad('maple',1,215,.140,var=.13),lambda:broad('maple',2,200,.150,var=.15),lambda:broad('oak',3,300,.128,width=.64,var=.13,gap=.26),lambda:broad('birch',4,430,.082,droop=.7,twigc=(.38,.27,.22),width=.80,var=.13,gap=.30),
      lambda:willow(5),lambda:blossom(6),lambda:needles(7),lambda:needles(8,True),
      lambda:broad('hazel',9,170,.138,width=.84,var=.13),lambda:fern(10),lambda:grassclump(11),lambda:broad('beech',12,330,.105,width=.66,var=.13,gap=.27)]
    from concurrent.futures import ProcessPoolExecutor
    import functools
    A=np.zeros((T*3,T*4,3)); N=np.zeros((T*3,T*4,3)); 
    import multiprocessing as mp
    tiles.append(lambda:broad('cherry',13,260,.118,width=.56,twigc=(.30,.21,.19),var=.13)) # what the cherry wears once the blossom is gone
    def run(i): r=tiles[i](); r[3].C=None; r[3].v=r[3].n=None; return r
    with mp.get_context('fork').Pool(4) as p: R=p.map(run,range(len(tiles)),chunksize=1); pickle.dump([(getattr(r[3],'k',1.),r[3].L,r[3].W,getattr(r[3],'S',[])) for r in R],open('build/twigs.pkl','wb')); R=R[:12]
    for i,(a,n,c,_) in enumerate(R):
        y,x=(i//4)*T,(i%4)*T; a=grade(a); A[y:y+T,x:x+T]=dilate(a,c); nn=dilate(n,c); N[y:y+T,x:x+T,:2]=nn[...,:2]*.5+.5; N[y:y+T,x:x+T,2]=c; print(i,'cover %.2f'%c.mean(),flush=True)
    np.savez_compressed('build/foliage.npz',A=A.astype('f4'),N=N.astype('f4'))
    Image.fromarray((np.clip(A*N[...,2:]+(1-N[...,2:])*np.array([.75,.82,.9]),0,1)*255).astype('u1')).save('shots/foliage.png'); Image.fromarray((np.clip(N,0,1)*255).astype('u1')).save('shots/foliage_n.png')
