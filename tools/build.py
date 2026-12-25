"""Modelling helpers for built things: bevelled boards, logs, lathes, shingled roofs. Everything also leaves a light copy for the ray tracer."""
import numpy as np, numba as nb
from mesh import *
AVG={TURF:(.027,.043,.009),LITTER:(.036,.019,.008),DIRT:(.16,.107,.051),PEBBLE:(.155,.133,.107),ROCK:(.147,.14,.125),MOSS:(.033,.051,.006),BARK_OAK:(.078,.055,.036),BARK_BIRCH:(.57,.52,.45),BARK_PINE:(.119,.055,.027),WOOD:(.190,.121,.073),ENDGRAIN:(.205,.119,.055),MASONRY:(.210,.186,.152),PLANK:(.345,.186,.085),LOGW:(.292,.155,.067),BOARD:(.225,.096,.038),SHAKE:(.120,.096,.073),LINEN:(.75,.73,.68),WOOL:(.66,.64,.61),IRON:(.55,.56,.60),GLAZE:(.72,.71,.68),LEATHER:(.74,.70,.66),PAGES:(.67,.60,.45),ROPE:(.67,.53,.30),PAINT:(.78,.77,.76),MORTAR:(.54,.48,.39),PAPER:(.88,.82,.70),PLAIN:(1,1,1),GLASS:(.05,.06,.06),EMIT:(1,1,1)}
TILE={WOOD:.9,PLANK:.95,LOGW:.95,BOARD:.52,SHAKE:.62,MASONRY:.72,LINEN:.13,WOOL:.19,IRON:.26,GLAZE:.16,LEATHER:.11,PAGES:.045,ROPE:.06,PAINT:.42,MORTAR:.45,PAPER:.30,FEATHER:.17,PLAIN:1.,BLOOM:1.}
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
BOXV=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)
BOXF=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
LOG_N=0
class Part(Mesh):
    def __init__(s,seed=0): super().__init__(); s.px=[]; s.rng=np.random.default_rng(seed); s.trace=True; s.dm=None; s.tone=(.74,.79,.85) # timber that has stood outside for some years
    def _m(s,mat,col,k):
        """the timber this part is made of, where the caller names none"""
        if mat is not None: return mat,col
        return (WOOD,col) if s.dm is None else (s.dm[k],np.asarray(col,float)*s.tone)
    def proxy(s,V,F,mat,col,emit=0.):
        if s.trace: a=np.array(AVG.get(mat,(.1,.1,.1)))*np.asarray(col,float)[:3]; s.px.append((np.asarray(V,float)[np.asarray(F)],a,emit))
    def put(s,o,R=None,p=(0,0,0),scale=1.,col=None):
        R=np.eye(3) if R is None else R; s.merge(o,R,p,scale,col)
        for t,c,e in getattr(o,'px',[]):
            if s.trace: s.px.append(((t*scale)@R.T+np.asarray(p,float),c if col is None else c*np.asarray(col),e))
        return s
    def box(s,c,size,R=None,mat=None,col=(1,1,1),b=.007,grain=None,tile=None,px=True,var=.07,ao=1.):
        mat,col=s._m(mat,col,0)
        tile=tile or TILE.get(mat,.9)
        c=np.asarray(c,float); h=np.asarray(size,float)/2; R=np.eye(3) if R is None else R; b=0 if LOG_N else min(b,h.min()*.7); g=int(np.argmax(h)) if grain is None else grain; k=1+s.rng.normal(0,var); col=np.asarray(col,float)*np.clip(k*np.array([1+s.rng.normal(0,var*.25),1,1-s.rng.normal(0,var*.25)]),.4,1.6); off=s.rng.random(2)*7
        V=[];N=[];U=[];F=[];idx={}
        for ax in range(3):
            for sg in(-1,1):
                u,v=[a for a in range(3) if a!=ax]; 
                for a in(-1,1):
                    for d in(-1,1):
                        p=np.zeros(3); p[ax]=sg*h[ax]; p[u]=a*(h[u]-b); p[v]=d*(h[v]-b); n=np.zeros(3); n[ax]=sg; idx[(ax,sg,a,d)]=len(V); V.append(p);N.append(n)
                        if g==ax: U.append((p[u]/tile+off[0],p[v]/tile+off[1]))
                        else: o=u if v==g else v; U.append((p[o]/tile+off[0]+ax*.37,p[g]/tile+off[1]))
                i=[idx[(ax,sg,a,d)] for a,d in((-1,-1),(1,-1),(1,1),(-1,1))]; F+=[(i[0],i[1],i[2]),(i[0],i[2],i[3])]
        def vid(ax,sg,o): u,v=[a for a in range(3) if a!=ax]; return idx[(ax,sg,o[u],o[v])]
        if LOG_N: b=0
        for e in range(3 if not LOG_N else 0): # bevels along axis e
            a,d=[x for x in range(3) if x!=e]
            for sa in(-1,1):
                for sd in(-1,1):
                    o0={a:sa,d:sd,e:-1};o1={a:sa,d:sd,e:1}; q=[vid(a,sa,o0),vid(a,sa,o1),vid(d,sd,o1),vid(d,sd,o0)]; F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
        for x in((-1,1) if not LOG_N else ()):
            for y in(-1,1):
                for z in(-1,1): o={0:x,1:y,2:z}; F.append((vid(0,x,o),vid(1,y,o),vid(2,z,o)))
        s.add(np.array(V)@R.T+c,np.array(N)@R.T,U,F,mat,col,ao)
        if px: s.proxy((BOXV*h)@R.T+c,BOXF,mat,col)
        return s
    def beam(s,a,b,w,t,mat=None,col=(1,1,1),up=(0,1,0),bev=.007,ext=0.,px=True,**k):
        """board from a to b, w across, t thick (along up)"""
        a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.linalg.norm(d);d/=L;up=np.asarray(up,float);x=np.cross(up,d)
        if np.linalg.norm(x)<1e-3: x=np.cross([1.,0,.01],d)
        x/=np.linalg.norm(x);y=np.cross(d,x); return s.box((a+b)/2,(w,t,L+2*ext),np.stack([x,y,d],1),mat,col,bev,2,px=px,**k)
    def log(s,a,b,r,mat=None,col=(1,1,1),n=10,r1=None,cap=True,wob=.02,px=True,tile=None,rings=3,capcol=None,wind=0.):
        mat,col=s._m(mat,col,1)
        tile=tile or TILE.get(mat,.9)
        n=min(n,LOG_N) if LOG_N else n; rings=2 if LOG_N else rings; cap=cap and not(LOG_N and r<.05)
        a=np.asarray(a,float);b=np.asarray(b,float); t=np.linspace(0,1,rings); P=a+(b-a)*t[:,None]; L=np.linalg.norm(b-a); q=s.rng.normal(0,wob*r*3,(rings,3)); q[0]=q[-1]=0; P=P+q*min(1,L/2); R=np.linspace(r,r1 or r,rings); ph=s.rng.random()*6; c=np.asarray(col)*(1+s.rng.normal(0,.06)); sh=lambda L,a_:np.broadcast_to(1+wob*np.sin(a_*2+ph)+wob*.7*np.sin(a_*3-ph)+wob*2*np.sin(L[:,None]*3+ph)*.3,(len(L),len(a_)))
        tube(s,P,R,n,mat,c,tile,vo=s.rng.random()*5,uo=s.rng.random(),shape=sh if wob else None,cap=cap,wind=wind)
        if px:
            d=(b-a)/L; x=np.cross(d,[0,1.,0]) if abs(d[1])<.9 else np.cross(d,[1.,0,0]); x/=np.linalg.norm(x); y=np.cross(d,x); m=6; V=[]; 
            for e,rr in((a,r),(b,r1 or r)): V+=[e+(x*np.cos(k*np.pi*2/m)+y*np.sin(k*np.pi*2/m))*rr for k in range(m)]
            F=[]; 
            for k in range(m): j=(k+1)%m; F+=[(k,j,m+k),(j,m+j,m+k)]
            for k in range(1,m-1): F+=[(0,k,k+1),(m,m+k,m+k+1)]
            s.proxy(V,F,mat,c)
        return s
    def path(s,P,r,mat=PLAIN,col=(1,1,1),n=6,px=False,tile=1.,cap=False,ao=1.): tube(s,np.asarray(P,float),r,n,mat,col,tile,ao=ao,cap=cap,capmat=mat); return s
    def lathe(s,prof,n=16,p=(0,0,0),R=None,mat=PLAIN,col=(1,1,1),tile=1.,px=False,sharp=(),a0=0,a1=2*np.pi,ell=1.,wind=0.):
        prof=np.asarray(prof,float); m=len(prof); R=np.eye(3) if R is None else R; d=np.gradient(prof,axis=0); nn=np.stack([d[:,1],-d[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
        segs=[]; st=0
        for i in list(sharp)+[m-1]: segs.append((st,i)); st=i
        cols=np.asarray(col,float); k=0
        for a_,b_ in segs:
            q=prof[a_:b_+1]; dd=np.gradient(q,axis=0) if len(q)>1 else d[a_:b_+1]; nm=np.stack([dd[:,1],-dd[:,0]],1); nm/=np.linalg.norm(nm,axis=1,keepdims=True)+1e-9; V=[];N=[];U=[];F=[];C=[]; an=np.linspace(a0,a1,n+1); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
            for i in range(len(q)):
                for j,a in enumerate(an): V.append((q[i,0]*np.cos(a),q[i,1],q[i,0]*np.sin(a)*ell));N.append((nm[i,0]*np.cos(a),nm[i,1],nm[i,0]*np.sin(a)));U.append((a/(2*np.pi)*max(1,round(2*np.pi*prof[:,0].max()/tile)),L[i]/tile)); C.append(cols[a_+i] if cols.ndim>1 else cols)
            w=n+1
            for i in range(len(q)-1):
                for j in range(n): F+=[(i*w+j,i*w+j+1,i*w+w+j),(i*w+j+1,i*w+w+j+1,i*w+w+j)]
            V=np.array(V)@R.T+np.asarray(p,float); s.add(V,np.array(N)@R.T,U,F,mat,C,1.,wind)
            if px: 
                st=max(1,n//8); jj=list(range(0,n,st)); G=[]
                for i in range(len(q)-1):
                    for x,j in enumerate(jj): j2=min(j+st,n); G+=[(i*w+j,i*w+j2,i*w+w+j),(i*w+j2,i*w+w+j2,i*w+w+j)]
                s.proxy(V,G,mat,cols.mean(0) if cols.ndim>1 else cols)
        return s
    def quad(s,P,n=None,mat=PLAIN,col=(1,1,1),uv=((0,0),(1,0),(1,1),(0,1)),px=False,emit=0.):
        P=np.asarray(P,float); n=np.cross(P[1]-P[0],P[2]-P[0]) if n is None else np.asarray(n,float); n=n/np.linalg.norm(n); s.add(P,np.tile(n,(4,1)),uv,[(0,1,2),(0,2,3)],mat,col)
        if px: s.proxy(P,[(0,1,2),(0,2,3)],mat,col,emit)
        return s
def blob(P0,F0,V): # smooth normals for closed meshes
    n=np.zeros_like(V); g=np.cross(V[F0[:,1]]-V[F0[:,0]],V[F0[:,2]]-V[F0[:,0]]); 
    for k in range(3): np.add.at(n,F0[:,k],g)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def ico(sub):
    t=(1+5**.5)/2; V=np.array([[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]],float); V/=np.linalg.norm(V[0]); F=np.array([[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]])
    for _ in range(sub):
        mid={};V=list(V);G=[]
        def m(a,b):
            k=(min(a,b),max(a,b))
            if k not in mid: p=V[a]+V[b]; mid[k]=len(V); V.append(p/np.linalg.norm(p))
            return mid[k]
        for a,b,c in F: x,y,z=m(a,b),m(b,c),m(c,a); G+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        V=np.array(V);F=np.array(G)
    return V,F
# ---- triangle BVH shared by the occlusion bake and the page
def build_bvh(T,leaf=4):
    lo,hi=T.min(1),T.max(1); c=(lo+hi)/2; nodes=[]; order=[]
    def area(a,b): d=np.maximum(b-a,0); return 2*(d[...,0]*d[...,1]+d[...,1]*d[...,2]+d[...,2]*d[...,0])
    def rec(ix):
        i=len(nodes); a,b=lo[ix].min(0),hi[ix].max(0); nodes.append([a,b,0,0,0]); 
        if len(ix)<=leaf: nodes[i][3]=len(order);nodes[i][4]=len(ix);order.extend(ix)
        else:
            best=(1e30,None); 
            for ax in range(3):
                o=ix[np.argsort(c[ix,ax],kind='stable')]; n=len(o); L=np.maximum.accumulate(hi[o],0);l=np.minimum.accumulate(lo[o],0);R=np.maximum.accumulate(hi[o][::-1],0)[::-1];r=np.minimum.accumulate(lo[o][::-1],0)[::-1]; k=np.arange(1,n); cost=area(l[:-1],L[:-1])*k+area(r[1:],R[1:])*(n-k); j=int(np.argmin(cost))
                if cost[j]<best[0]: best=(cost[j],(o[:j+1],o[j+1:]))
            rec(best[1][0]);rec(best[1][1])
        nodes[i][2]=len(nodes)
    import sys; sys.setrecursionlimit(100000); rec(np.arange(len(T))); return nodes,np.array(order)
@nb.njit(parallel=True,cache=True)
def occl(P,N,D,nmin,nmax,nskip,nf,nc,V0,E1,E2,maxd,eps):
    out=np.zeros(len(P)); nn=len(nmin)
    for q in nb.prange(len(P)):
        acc=0.0;wt=0.0
        for k in range(len(D)):
            dx,dy,dz=D[k,0],D[k,1],D[k,2]; c=dx*N[q,0]+dy*N[q,1]+dz*N[q,2]
            if c<=0.02: continue
            ox=P[q,0]+N[q,0]*eps;oy=P[q,1]+N[q,1]*eps;oz=P[q,2]+N[q,2]*eps; wt+=c; best=maxd; i=0; ix=1/(dx+1e-12);iy=1/(dy+1e-12);iz=1/(dz+1e-12)
            while i<nn:
                a=(nmin[i,0]-ox)*ix;b=(nmax[i,0]-ox)*ix;t0=min(a,b);t1=max(a,b);a=(nmin[i,1]-oy)*iy;b=(nmax[i,1]-oy)*iy;t0=max(t0,min(a,b));t1=min(t1,max(a,b));a=(nmin[i,2]-oz)*iz;b=(nmax[i,2]-oz)*iz;t0=max(t0,min(a,b));t1=min(t1,max(a,b))
                if t1<max(t0,0.0) or t0>best: i=nskip[i]; continue
                if nc[i]>0:
                    for j in range(nf[i],nf[i]+nc[i]):
                        e1=E1[j];e2=E2[j];hx=dy*e2[2]-dz*e2[1];hy=dz*e2[0]-dx*e2[2];hz=dx*e2[1]-dy*e2[0];dt=e1[0]*hx+e1[1]*hy+e1[2]*hz
                        if abs(dt)<1e-12: continue
                        f=1/dt;sx=ox-V0[j,0];sy=oy-V0[j,1];sz=oz-V0[j,2];u=f*(sx*hx+sy*hy+sz*hz)
                        if u<0 or u>1: continue
                        qx=sy*e1[2]-sz*e1[1];qy=sz*e1[0]-sx*e1[2];qz=sx*e1[1]-sy*e1[0];v=f*(dx*qx+dy*qy+dz*qz)
                        if v<0 or u+v>1: continue
                        t=f*(e2[0]*qx+e2[1]*qy+e2[2]*qz)
                        if t>1e-5 and t<best: best=t
                    i=nskip[i]
                else: i+=1
            acc+=c*(best/maxd)**.6
        out[q]=acc/max(wt,1e-6)
    return out
def bake_ao(m,ground=None,maxd=1.4,rays=96,extra=None,eps=.006):
    T=m['v'][m['f']]; 
    if extra is not None: T=np.concatenate([T,extra])
    if ground is not None: g=ground; q=60.; T=np.concatenate([T,np.array([[[-q,g,-q],[q,g,-q],[q,g,q]],[[-q,g,-q],[q,g,q],[-q,g,q]]])])
    nodes,o=build_bvh(T); T=T[o]; i=np.arange(rays)+.5; y=1-2*i/rays; r=np.sqrt(1-y*y); a=i*2.399963; D=np.stack([r*np.cos(a),y,r*np.sin(a)],1)
    A=occl(m['v'],m['n'],D,np.array([n[0] for n in nodes]),np.array([n[1] for n in nodes]),np.array([n[2] for n in nodes]),np.array([n[3] for n in nodes]),np.array([n[4] for n in nodes]),T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0],maxd,eps); m['a']=m['a']*np.clip(.06+1.02*A,0,1); return m
class Tracer:
    """collects light copies and lays them out for the page's shader"""
    def __init__(s): s.P=[]
    def add(s,px):
        T=np.concatenate([p[0] for p in px]); mats=[];mi=[]
        for t,c,e in px:
            k=(tuple(np.round(np.clip(c,0,1),3)),round(e,2))
            if k not in mats: mats.append(k)
            mi+= [mats.index(k)]*len(t)
        nodes,o=build_bvh(T); s.P.append((nodes,T[o],np.array(mi)[o],mats)); return len(s.P)-1
    def pack(s):
        nn=sum(len(p[0]) for p in s.P); nt=sum(len(p[1]) for p in s.P); nm=sum(len(p[3]) for p in s.P); D=np.zeros((nn*2+nt*3+nm,4),'f4'); a=0;t0=nn*2;m0=nn*2+nt*3; meta=[]
        for nodes,T,mi,mats in s.P:
            for i,(l,h,sk,f,c) in enumerate(nodes): D[(a+i)*2]=[*l,sk]; D[(a+i)*2+1]=[*h,((t0+f*3)<<3|c) if c else 0]
            D[t0:t0+len(T)*3:3,:3]=T[:,0]; D[t0:t0+len(T)*3:3,3]=m0+mi; D[t0+1:t0+len(T)*3:3,:3]=T[:,1]-T[:,0]; D[t0+2:t0+len(T)*3:3,:3]=T[:,2]-T[:,0]
            for i,(c,e) in enumerate(mats): D[m0+i]=[*c,e]
            meta.append(dict(root=a,lo=np.round(nodes[0][0]-.01,3).tolist(),hi=np.round(nodes[0][1]+.01,3).tolist())); a+=len(nodes);t0+=len(T)*3;m0+=len(mats)
        assert (t0<<3)<2**24; print('bvh nodes',nn,'tris',nt,'texels',len(D)); return D,meta
