"""The leafy shoots of the twig sheet again, but as geometry: every leaf a small curved surface. Two versions each, for arm's length and for a few steps away."""
import numpy as np, pickle
from leaves import LI
def strip(L,W,seg,sides,fold,curl,twist):
    t=np.linspace(0,1,seg+1); us=np.linspace(-1,1,sides+1); ang=curl*t; d=np.diff(t)
    y=np.r_[0,np.cumsum(np.cos((ang[1:]+ang[:-1])/2)*d)]*L; z=-np.r_[0,np.cumsum(np.sin((ang[1:]+ang[:-1])/2)*d)]*L; T,U=np.meshgrid(t,us,indexing='ij'); c,s=np.cos(twist*T),np.sin(twist*T); x=U*W/2; w=np.abs(U)*W/2*fold
    P=np.stack([x*c-w*s,np.broadcast_to(y[:,None],T.shape),z[:,None]+w*c+x*s],-1); m=max(3,sides); 
    # smooth normals from the formula of the surface
    e=1e-3; f=lambda T,U:(lambda a,c,s:np.stack([U*W/2*c-np.abs(U)*W/2*fold*s,np.sin(a)/np.where(np.abs(curl)<1e-4,1,curl)*L if abs(curl)>1e-4 else T*L,(np.cos(a)-1)/(curl if abs(curl)>1e-4 else 1)*L+np.abs(U)*W/2*fold*c+U*W/2*s],-1))(curl*T,np.cos(twist*T),np.sin(twist*T))
    U2=np.where(np.abs(U)<1e-6,1e-3,U)*.75; n=np.cross((f(T,U2+e)-f(T,U2-e)),(f(T+e,U2)-f(T-e,U2))); n[np.abs(U)<1e-6]*=[0,1,1]; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-12
    k=sides+1; F=[]
    for i in range(seg):
        for j in range(sides): a=i*k+j; F+=[(a,a+1,a+k),(a+1,a+k+1,a+k)]
    return P.reshape(-1,3),n.reshape(-1,3),np.stack([(U+1)/2,T],-1).reshape(-1,2),np.array(F)
class B:
    def __init__(s): s.v=[];s.n=[];s.t=[];s.c=[];s.r=[];s.l=[];s.f=[];s.k=0
    def add(s,P,N,T,F,layer,tint,rnd): m=len(P); s.v.append(P);s.n.append(N);s.t.append(T);s.c.append(np.tile(tint,(m,1)));s.r.append(np.full(m,rnd));s.l.append(np.full(m,layer));s.f.append(F+s.k);s.k+=m
    def done(s): return {k:np.concatenate(getattr(s,k)) for k in 'vntcrlf'}
def resample(p,n):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,L[-1],n+1); return np.stack([np.interp(t,L,p[:,i]) for i in range(3)],1),L[-1]
def build(k,leaves,stems,sprays,hi,rng,tw_mean):
    b=B(); lin=lambda c:np.clip(np.asarray(c,float),0,1.6)**2.2
    for R,p,L,W,fold,curl,twist,kind,tint in leaves:
        r=rng.random()
        if kind=='flower':
            n=2 if hi else 1; g=np.linspace(-1,1,n+1); X,Y=np.meshgrid(g,g,indexing='xy'); rr=X**2+Y**2; P=np.stack([X*L/2,Y*L/2,rr*L*.11],-1).reshape(-1,3); N=np.stack([-X*.35,-Y*.35,1+0*X],-1).reshape(-1,3); T=np.stack([(X+1)/2,(Y+1)/2],-1).reshape(-1,2); F=np.array([(q:=i*(n+1)+j,q+1,q+n+1) if h==0 else (i*(n+1)+j+1,i*(n+1)+j+n+2,i*(n+1)+j+n+1) for i in range(n) for j in range(n) for h in(0,1)])
        elif kind=='pinna': P,N,T,F=strip(L,W,4 if hi else 2,2 if hi else 1,fold,curl,twist)
        else: P,N,T,F=strip(L,W,(3 if L<.2 else 4) if hi else 1,2 if hi else 1,fold,curl if hi else curl*.5,twist)
        b.add(P@R.T+p,N@R.T,T,F,LI[kind],lin(tint),r)
    for q,kind,w in sprays:
        q,L=resample(q,(3 if L_(q)>.2 else 2) if hi else 1); d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); v1=1.; v0=max(0,1-L/.30); r0=rng.uniform(0,np.pi); ns=3 if hi else 2; q=np.r_[q,[q[-1]+d[-1]*.012]]; d=np.r_[d,[d[-1]]]; tv=np.linspace(v0,1,len(q))
        for a in range(ns):
            an=r0*.25+a*np.pi/ns; u=np.cross(d,[0,0,1.]); u/=np.linalg.norm(u,axis=1,keepdims=True); f=np.cross(u,d); s_=u*np.cos(an)+f*np.sin(an); n_=-u*np.sin(an)+f*np.cos(an); m=len(q); P=np.concatenate([q-s_*w/2,q+s_*w/2]); N=np.concatenate([n_*.75-s_*.5,n_*.75+s_*.5]); T=np.concatenate([np.c_[np.zeros(m),tv],np.c_[np.ones(m),tv]]); F=[]
            for i in range(m-1): F+=[(i,i+m,i+1),(i+m,i+m+1,i+1)]
            b.add(P,N,T,np.array(F),LI[kind],np.array([1,1,1.]),rng.random())
    if not sprays:
        for p,r0,r1,col in stems:
            n=min(len(p)-1,3) if hi else 1; q,L=resample(p,n); d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; u=np.cross(d,[0,0,1.]); u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9; f=np.cross(u,d); r=np.linspace(r0,r1,n+1)[:,None]*.8; ns=3; P=[];N=[];T=[];F=[]
            for j in range(ns+1): a=j*2*np.pi/ns+.5; e=u*np.cos(a)+f*np.sin(a); P.append(q+e*r); N.append(e); T.append(np.c_[np.full(n+1,j/ns),np.linspace(0,min(1,L*2.2),n+1)])
            for j in range(ns):
                for i in range(n): a=j*(n+1)+i; F+=[(a,a+n+1,a+1),(a+1,a+n+1,a+n+2)]
            b.add(np.concatenate(P),np.concatenate(N),np.concatenate(T),np.array(F),LI['twig'],lin(col/tw_mean),.0)
    m=b.done(); m['v'][:,0]=(m['v'][:,0]-.5)*k; m['v'][:,1]*=k; m['n']/=np.linalg.norm(m['n'],axis=1,keepdims=True)+1e-9; return m
def L_(q): return np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
def pack():
    """-> bytes per vertex (20), indices, table [v0,nv,i0,ni] for near and far of each sheet tile"""
    T=pickle.load(open('build/twigs.pkl','rb')); tm=np.load('build/leaves.npz')['A'][LI['twig']].mean((0,1)); V=[];I=[];tab=[]; v0=i0=0
    for ti,(k,l,w,s) in enumerate(T):
        row=[]
        for hi in(1,0):
            if not l and not s: row+=[0,0,0,0]; continue
            m=build(k,l,w,s,hi,np.random.default_rng(ti),tm); n=len(m['v']); o=np.zeros(n,dtype=[('p','<i2',4),('n','i1',4),('t','u1',4),('c','u1',4)]); o['p'][:,:3]=np.round(np.clip(m['v']/2,-1,1)*32767); o['p'][:,3]=np.round(m['r']*32767); o['n'][:,:3]=np.round(m['n']*127); o['n'][:,3]=m['l']; o['t'][:,:2]=np.round(np.clip(m['t'],0,1)*255); o['c'][:,:3]=np.round(np.clip(m['c']/1.6,0,1)*255)
            assert n<65536; V.append(np.frombuffer(o.tobytes(),'u1').reshape(-1,20)); I.append(m['f'].ravel().astype('u2')); row+=[v0,n,i0,m['f'].size]; v0+=n; i0+=m['f'].size
        tab.append(row)
    return np.concatenate(V),np.concatenate(I),tab
if __name__=='__main__':
    V,I,t=pack(); print(len(V),len(I)); [print(i,r[1],r[3]//3,r[5],r[7]//3) for i,r in enumerate(t)]
