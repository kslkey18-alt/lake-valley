"""Mesh container and helpers shared by every model builder. Units are metres, y up."""
import numpy as np
from scipy.spatial import cKDTree
TURF,LITTER,DIRT,PEBBLE,ROCK,MOSS,BARK_OAK,BARK_BIRCH,BARK_PINE,WOOD,ENDGRAIN,MASONRY=range(12)
PLANK,LOGW,BOARD,SHAKE=32,33,34,35   # second row of the big sheet
LINEN,WOOL,IRON,GLAZE,LEATHER,PAGES,ROPE,PAINT,MORTAR,PAPER,FEATHER=range(48,59)   # small stuff, sheet of its own
BLOOM=60 # flowers in boxes and pots: gone in winter
PLAIN=12   # no texture, vertex colour only
GLASS=13; EMIT=14; WATERFALL=15
FOL=16     # 16.. foliage atlas tiles (4x3)
F_MAPLE,F_MAPLE2,F_OAK,F_BIRCH,F_WILLOW,F_CHERRY,F_SPRUCE,F_PINE,F_HAZEL,F_FERN,F_GRASS,F_BEECH=[16+i for i in range(12)]
class Mesh:
    def __init__(s): s.v=[];s.n=[];s.t=[];s.m=[];s.c=[];s.a=[];s.w=[];s.f=[];s.k=0
    def add(s,V,N,UV,F,mat,col=(1,1,1),ao=1.,wind=0.):
        V=np.asarray(V,float).reshape(-1,3); n=len(V); s.v.append(V); s.n.append(np.where(np.isfinite(np.asarray(N,float)),np.asarray(N,float),.577).reshape(-1,3)); s.t.append(np.asarray(UV,float).reshape(-1,2)); s.m.append(np.broadcast_to(np.asarray(mat,int),(n,)).copy()); s.c.append(np.broadcast_to(np.asarray(col,float),(n,3)).copy()); s.a.append(np.broadcast_to(np.asarray(ao,float),(n,)).copy()); s.w.append(np.broadcast_to(np.asarray(wind,float),(n,)).copy()); s.f.append(np.asarray(F,int).reshape(-1,3)+s.k); s.k+=n; return s
    def merge(s,o,R=None,p=(0,0,0),scale=1.,col=None):
        o=o.done(); R=np.eye(3) if R is None else R; V=(o['v']*scale)@R.T+np.asarray(p,float); return s.add(V,o['n']@R.T,o['t'],o['f'],o['m'],o['c'] if col is None else o['c']*np.asarray(col),o['a'],o['w'])
    def done(s):
        if isinstance(s,dict): return s
        c=np.concatenate; n=c(s.n); n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12); return dict(v=c(s.v),n=n,t=c(s.t),m=c(s.m),c=c(s.c),a=c(s.a),w=c(s.w),f=c(s.f))
def frames(P):
    d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12; x=np.cross([0,0,1.],d[0]); 
    if np.linalg.norm(x)<.1: x=np.cross([1.,0,0],d[0])
    x/=np.linalg.norm(x); X=[x]
    for i in range(1,len(P)): x=X[-1]-d[i]*(X[-1]@d[i]); X.append(x/(np.linalg.norm(x)+1e-12))
    X=np.array(X); return d,X,np.cross(d,X)
def tube(M,P,R,n,mat,col=(1,1,1),tile=1.,ao=1.,wind=0.,cap=False,shape=None,vo=0.,around=None,capmat=None,uo=0.):
    P=np.asarray(P,float); R=np.broadcast_to(np.asarray(R,float),(len(P),)); d,X,Y=frames(P); a=np.linspace(0,2*np.pi,n+1); ca,sa=np.cos(a),np.sin(a); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    rr=R[:,None]*(np.ones((len(P),n+1)) if shape is None else shape(L,a)); V=P[:,None]+X[:,None]*(rr*ca)[...,None]+Y[:,None]*(rr*sa)[...,None]
    dR=np.gradient(R)/np.maximum(np.gradient(L),1e-6) if len(P)>1 else 0*R
    N=X[:,None]*ca[None,:,None]+Y[:,None]*sa[None,:,None]-d[:,None]*dR[:,None,None]
    if shape is not None:
        Va=np.concatenate([V[:,-2:-1],V[:,:],V[:,1:2]],1); T1=Va[:,2:]-Va[:,:-2]; T2=np.gradient(V,axis=0); N2=np.cross(T1,T2); N2*=np.sign((N2*N).sum(-1,keepdims=True)); N=N2
    k=around if around else max(1,round(2*np.pi*R.max()/tile)); UV=np.stack(np.broadcast_arrays(a[None]/(2*np.pi)*k+uo,((L+vo)/tile)[:,None]),-1); m=n+1; F=[]
    for i in range(len(P)-1):
        for j in range(n): p=i*m+j; F+=[(p,p+m,p+1),(p+1,p+m,p+m+1)]
    M.add(V,N,UV,F,mat,np.repeat(np.broadcast_to(np.asarray(col,float),(len(P),3)),m,0) if np.ndim(col)>1 else col,np.repeat(np.broadcast_to(ao,(len(P),)),m),np.repeat(np.broadcast_to(wind,(len(P),)),m))
    if cap:
        for e,sg in ((0,-1),(len(P)-1,1)):
            ring=V[e,:n]; c=ring.mean(0); uv=np.stack([.5+.46*ca[:n],.5+.46*sa[:n]],1); M.add(np.r_[[c],ring],np.tile(d[e]*sg,(n+1,1)),np.r_[[[.5,.5]],uv],[((0,1+j,1+(j+1)%n) if sg>0 else (0,1+(j+1)%n,1+j)) for j in range(n)],ENDGRAIN if capmat is None else capmat,(1,1,1) if capmat is None else col,float(np.broadcast_to(ao,(len(P),))[e]))
    return M
def fixwind(m):
    """make triangle winding agree with the normals"""
    v,f,n=m['v'],m['f'],m['n']; g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); s=(g*(n[f[:,0]]+n[f[:,1]]+n[f[:,2]])).sum(1)<0; f[s]=f[s][:,[0,2,1]]; return m
