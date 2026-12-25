"""Things people live with, modelled at the size of the hand that uses them. Every maker returns a Part standing on y=0 unless it says otherwise."""
import numpy as np
from build import *
from noise import fbm, ss
Q=1. # how finely things are turned; the cabin asks for less where nobody can come close
def qn(n,lo=5): return max(lo,int(round(n*Q)))
def spline(P,k=8):
    """points along a smooth curve through P"""
    k=max(1,int(round(k*Q)))
    P=np.asarray(P,float); E=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; o=[]
    for i in range(1,len(E)-2):
        for t in np.linspace(0,1,k,endpoint=False): a,b,c,d=E[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(P[-1]); return np.array(o)
def turned(M,prof,n=40,p=(0,0,0),R=None,mat=PLAIN,col=(1,1,1),k=5,sharp=(),tile=None,px=False,ell=1.,cols=None):
    """lathe through a smooth profile; indices in `sharp` stay as edges"""
    prof=np.asarray(prof,float); cut=[0]+sorted(sharp)+[len(prof)-1]; tile=tile or TILE.get(mat,1.)
    for a,b in zip(cut[:-1],cut[1:]):
        q=prof[a:b+1]; q=spline(q,k) if len(q)>2 else q; q[:,0]=np.maximum(q[:,0],0); M.lathe(q,qn(n),p,R,mat,col,tile,px,ell=ell)
    return M
def wire(M,P,r,mat=IRON,col=(.2,.2,.2),n=10,k=8,flat=1.,cap=True,tile=None,twist=0.):
    """swept round or oval bar through points; r may vary along it"""
    P=spline(P,k); r=np.atleast_1d(np.asarray(r,float)); r=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(r)),r) if len(r)>1 else np.full(len(P),r[0]); sh=None if flat==1. else (lambda L,a:np.broadcast_to(1/np.sqrt(np.cos(a)**2+(np.sin(a)/flat)**2),(len(L),len(a)))); tube(M,P,r,qn(n,4),mat,col,tile or TILE.get(mat,1.),cap=cap,capmat=mat,shape=sh); return M
def soft(M,size,p=(0,0,0),R=None,mat=LINEN,col=(1,1,1),e=.38,n=14,m=9,puff=1.,sag=0.,tile=None,seed=0,wr=.0):
    """a stuffed or worn block: rounded in all directions. e near 0 is a brick, 1 a ball"""
    n=max(2,int(round(n*Q)));m=max(2,int(round(m*Q))); u=np.linspace(-np.pi,np.pi,4*n+1); v=np.linspace(-np.pi/2,np.pi/2,2*m+1); c=lambda x:np.sign(np.cos(x))*np.abs(np.cos(x))**e; s=lambda x:np.sign(np.sin(x))*np.abs(np.sin(x))**e; U,V=np.meshgrid(u,v); h=np.asarray(size,float)/2; X=np.stack([h[0]*c(V)*c(U),h[1]*s(V),h[2]*c(V)*s(U)],-1)
    if wr: X+=wr*fbm(X[...,0]*9+seed,X[...,2]*9+X[...,1]*7,3,seed)[...,None]*np.array([.3,1,.3])
    if sag: X[...,1]-=sag*(1-(X[...,0]/h[0])**2)*(1-(X[...,2]/h[2])**2)*(X[...,1]>0)
    a=np.gradient(X,axis=1);b=np.gradient(X,axis=0); N=np.cross(b,a); bad=np.linalg.norm(N,axis=-1)<1e-9; N[bad]=(X/h)[bad]; N/=np.linalg.norm(N,axis=-1,keepdims=True); N*=np.where((N*X).sum(-1,keepdims=True)<0,-1,1); t=tile or TILE.get(mat,1.); an=np.abs(N); UV=np.where((an[...,1]>=np.maximum(an[...,0],an[...,2]))[...,None],X[...,[0,2]],np.where((an[...,0]>an[...,2])[...,None],X[...,[2,1]],X[...,[0,1]]))/t; w=4*n+1; F=[]
    for j in range(2*m):
        for i in range(4*n): q=j*w+i; F+=[(q,q+1,q+w),(q+1,q+w+1,q+w)]
    # box mapping needs its own corners where the direction changes
    V_=X.reshape(-1,3);N_=N.reshape(-1,3);F=np.array(F); fn=np.abs(np.cross(V_[F[:,1]]-V_[F[:,0]],V_[F[:,2]]-V_[F[:,0]])); ok=fn.sum(1)>1e-12; F=F[ok];fn=fn[ok]; ax=np.argmax(fn,1); R=np.eye(3) if R is None else R
    for k,(a_,b_) in enumerate(((2,1),(0,2),(0,1))):
        f=F[ax==k]
        if len(f)==0: continue
        ix,inv=np.unique(f.ravel(),return_inverse=True); M.add(V_[ix]@R.T+np.asarray(p,float),N_[ix]@R.T,V_[ix][:,[a_,b_]]/t+seed*.37,inv.reshape(-1,3),mat,col)
    return M
def hewn(M,c,size,R=None,mat=MASONRY,col=(1,1,1),rng=None,rough=.010,rd=.030,sub=3,px=True,tile=None,skip=()):
    """a dressed stone: softened corners, uneven faces, mapped face by face"""
    r=rng or M.rng; h=np.asarray(size,float)/2; c=np.asarray(c,float); R=np.eye(3) if R is None else R; rd=min(rd,h.min()*.8); t=tile or TILE[MASONRY]; k=(1+r.normal(0,.10))*np.array([1+r.normal(0,.035),1,1+r.normal(0,.045)])*np.asarray(col,float); sd=int(r.integers(1,9999)); off=r.random(3)*7; tl=r.normal(0,.012,3)
    for ax in range(3):
        u,v=[a for a in range(3) if a!=ax]; nu=max(2,min(sub+2,int(np.ceil(h[u]*2/.10)))) if sub>1 else 1; nv=max(2,min(sub+2,int(np.ceil(h[v]*2/.10)))) if sub>1 else 1
        for sg in(-1,1):
            if (ax,sg) in skip: continue
            # rings of vertices close to the edge carry the rounding
            gu=np.r_[-h[u],np.linspace(-h[u]+rd,h[u]-rd,nu+1),h[u]]; gv=np.r_[-h[v],np.linspace(-h[v]+rd,h[v]-rd,nv+1),h[v]]; A,B=np.meshgrid(gu,gv,indexing='ij'); P=np.zeros(A.shape+(3,)); P[...,u]=A;P[...,v]=B;P[...,ax]=sg*h[ax]
            I=np.clip(P,-(h-rd),h-rd); d=P-I; l=np.linalg.norm(d,axis=-1,keepdims=True); N=d/np.maximum(l,1e-9); P=I+N*rd
            if rough: q=P*7; w=fbm(q[...,0]+q[...,1]*.7+sd,q[...,2]-q[...,1]*.6+sd*.3,3,sd%97); P=P+N*(w*rough)[...,None]; P=P*(1+tl*np.array([0,0,0]))
            a=np.gradient(P,axis=0);b=np.gradient(P,axis=1); G=np.cross(a,b); G/=np.linalg.norm(G,axis=-1,keepdims=True)+1e-9; G*=np.sign((G*N).sum(-1,keepdims=True)+1e-9); N2=N*.45+G*.55; m,n=A.shape; F=[]
            for i in range(m-1):
                for j in range(n-1): q=i*n+j; F+=[(q,q+n,q+1),(q+1,q+n,q+n+1)]
            M.add(P.reshape(-1,3)@R.T+c,N2.reshape(-1,3)@R.T,P[...,[u,v]].reshape(-1,2)/t+off[ax],F,mat,k)
    if px: M.proxy((BOXV*h)@R.T+c,BOXF,mat,k)
    return M
def sheet(M,f,nu,nv,mat=LINEN,col=(1,1,1),tile=None,both=True,uvs=None,cols=None):
    """cloth given by f(u,v) -> point, u and v in 0..1"""
    nu=max(1,int(round(nu*min(1,Q*1.2))));nv=max(1,int(round(nv*min(1,Q*1.2)))); U,V=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij'); P=f(U,V); a=np.gradient(P,axis=0);b=np.gradient(P,axis=1); N=np.cross(a,b); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; t=tile or TILE.get(mat,1.); lu=np.cumsum(np.linalg.norm(np.diff(P,axis=0,prepend=P[:1]),axis=-1),0);lv=np.cumsum(np.linalg.norm(np.diff(P,axis=1,prepend=P[:,:1]),axis=-1),1); UV=np.stack([lu,lv],-1)/t; F=[]; n=nv+1
    for i in range(nu):
        for j in range(nv): q=i*n+j; F+=[(q,q+n,q+1),(q+1,q+n,q+n+1)]
    c=np.asarray(col,float) if cols is None else cols(U,V).reshape(-1,3); F=np.array(F); M.add(P.reshape(-1,3),N.reshape(-1,3),UV.reshape(-1,2),F,mat,c)
    if both: M.add(P.reshape(-1,3)-N.reshape(-1,3)*.0012,-N.reshape(-1,3),UV.reshape(-1,2),F[:,::-1],mat,c)
    return M
# ---------------------------------------------------------------- table things
def mug(col=(.80,.76,.66),foot=(.52,.33,.21),drink=(.045,.018,.008),seed=0):
    M=Part(seed); M.trace=False; r,h=.0415,.093
    turned(M,[(0,.002),(r*.70,.002),(r*.74,0),(r*.80,.0015),(r*.84,.008)],44,mat=GLAZE,col=foot,sharp=(1,)); turned(M,[(r*.84,.008),(r*.97,.020),(r,.040),(r*.985,.070),(r*1.0,h-.003),(r*.985,h),(r*.93,h-.002)],44,mat=GLAZE,col=col); turned(M,[(r*.93,h-.002),(r*.90,h*.7),(r*.90,.022),(r*.70,.012),(0,.011)],44,mat=GLAZE,col=np.array(col)*.96); M.lathe([(r*.905,h*.80),(0,h*.80)],32,mat=PLAIN,col=drink)
    wire(M,[(r*.93,h*.80,0),(r+.012,h*.845,0),(r+.0275,h*.70,0),(r+.0285,h*.48,0),(r+.016,h*.27,0),(r*.90,h*.20,0)],[.0058,.0050,.0048,.0048,.0050,.0062],GLAZE,col,12,7,1.45); return M
def kettle(col=(.105,.205,.225)):
    M=Part(1); M.trace=False; B=(.115,.10,.09)
    turned(M,[(0,.003),(.066,.003),(.074,.0),(.079,.004),(.081,.010)],56,mat=IRON,col=B,sharp=(1,)); turned(M,[(.081,.010),(.0935,.030),(.0965,.052),(.090,.078),(.073,.101),(.053,.1135),(.0475,.1155)],56,mat=GLAZE,col=col,k=7); turned(M,[(.0475,.1155),(.0490,.1185),(.0465,.1205),(.0440,.1195)],56,mat=IRON,col=(.42,.40,.36))
    turned(M,[(.0455,.1195),(.0440,.1235),(.030,.1290),(.012,.1325),(.006,.1335)],48,mat=GLAZE,col=col); turned(M,[(.0055,.132),(.0050,.138),(.0095,.1445),(.0125,.1515),(.0100,.1575),(0,.1595)],28,mat=BOARD,col=(.55,.42,.36),tile=.2)
    wire(M,[(.060,.050,0),(.092,.056,0),(.116,.078,0),(.128,.108,0),(.144,.128,0),(.156,.1325,0)],[.0205,.0185,.0140,.0110,.0092,.0098],GLAZE,col,18,8,cap=False); wire(M,[(.156,.1325,0),(.1585,.1330,0)],[.0098,.0070],GLAZE,(.03,.03,.03),18,2)
    for x in(-1,1):
        soft(M,(.012,.024,.020),(x*.0585,.113,0),mat=IRON,col=B,e=.6,n=4,m=4)
    a=np.linspace(0,np.pi,9); pts=[(-.0605*np.cos(q)*1.02,.116+.098*np.sin(q)**.85,0) for q in a]; wire(M,pts,.0030,IRON,B,10,5); g=[p for p in pts[3:6]]; g=np.array(g)+[0,.0,0]; wire(M,[g[0]*[.85,1,1]+[0,.002,0],g[1]+[0,.0008,0],g[2]*[.85,1,1]+[0,.002,0]],[.0075,.0092,.0092,.0075],BOARD,(.50,.36,.28),16,8,tile=.2); return M
def book(w,h,t,col,rng=None,gold=(.62,.46,.18),lying=False,px=False):
    """spine at x=0 facing -x, fore-edge at +x, tail at y=0; t is the thickness along z"""
    M=Part(2); M.trace=False; b=.0026; o=.0035; pg=t-2*b; col=np.asarray(col,float)
    for z in(-1,1): M.box((w/2+.0015,h/2,z*(t/2-b/2)),(w-.003,h,b),mat=LEATHER,col=col,b=.0009,var=0,grain=1)
    # the back: a shallow round, with raised bands
    a=np.linspace(-1,1,9); r=t*.5; P=np.array([(-.0050*np.sqrt(max(0,1-q*q))*1.0-.0002+.0035*abs(q)**6,0,q*r) for q in a]); N=np.gradient(P,axis=0); N=np.stack([-N[:,2],N[:,1]*0,N[:,0]],1); N/=np.linalg.norm(N,axis=1,keepdims=True); N*=np.sign(-N[:,:1]-1e-6*np.sign(N[:,:1])+0) if False else np.where(N[:,:1]>0,-1,1); V=np.r_[P,P+[0,h,0]]; F=[(i,i+1,i+9) for i in range(8)]+[(i+1,i+10,i+9) for i in range(8)]; M.add(V,np.r_[N,N],np.r_[np.c_[a*r,a*0],np.c_[a*r,a*0+h]]/TILE[LEATHER],F,LEATHER,col*.94)
    if t>.018:
        for f in(.16,.30,.72,.86): wire(M,[(p[0]-.0004,h*f,p[2]) for p in P[1:-1:3]],.0011,LEATHER,col*.90,6,4,1.,False)
        M.quad([(-.0056,h*.50,-t*.26),(-.0056,h*.50,t*.26),(-.0056,h*.60,t*.26),(-.0056,h*.60,-t*.26)],(-1,0,0),PLAIN,np.array(gold)*.9)
    M.box((w/2-.0015,h/2,0),(w-2*o,h-2*o,pg),mat=PAGES,col=(1,1,1),b=.0012,var=.03,grain=1,tile=TILE[PAGES]) # leaves lie across the thickness
    if lying: # a stamped frame on the cover that can be seen
        for x0,y0,x1,y1 in((.012,.012,w-.014,.0132),(.012,h-.0132,w-.014,h-.012),(.012,.012,.0132,h-.012),(w-.0152,.012,w-.014,h-.012)): M.quad([(x0,y0,t/2+.0003),(x1,y0,t/2+.0003),(x1,y1,t/2+.0003),(x0,y1,t/2+.0003)],(0,0,1),PLAIN,gold)
        M.quad([(w*.30,h*.62,t/2+.0003),(w*.72,h*.62,t/2+.0003),(w*.72,h*.665,t/2+.0003),(w*.30,h*.665,t/2+.0003)],(0,0,1),PLAIN,gold)
    if px: M.trace=True; M.proxy(BOXV*np.array([w/2,h/2,t/2])+[w/2,h/2,0],BOXF,LEATHER,col)
    return M
def open_book():
    M=Part(3); M.trace=False; w,h=.135,.20
    M.box((0,.0022,0),(2*w+.012,.0035,h+.008),mat=LEATHER,col=(.30,.09,.07),b=.0010,var=0)
    for s in(-1,1):
        f=lambda U,V,s=s:np.stack([s*w*U,.0045+.0155*np.sin(np.clip(U*1.25,0,1)*np.pi)**.8*(1-U*.35)+.0025*(1-U),(V-.5)*h*(-s)],-1); sheet(M,f,16,2,PAPER,(1,.98,.92),both=False)
        for x in(1.,): M.quad([(s*w*x,.004,-h/2),(s*w*x,.004,h/2),(s*w*x,.0125,h/2),(s*w*x,.0125,-h/2)],(s,0,0),PAGES,(1,1,1),uv=((0,0),(4,0),(4,.2),(0,.2)))
        r=np.random.default_rng(5+s)
        for k in range(15): # lines of print
            z=-h/2+.022+k*.0108; l=.40 if k in(5,14) else r.uniform(.74,.80); u0,u1=.14,.14+l; q=lambda u,dz:(s*w*u,.0050+.0155*np.sin(min(u*1.25,1)*np.pi)**.8*(1-u*.35)+.0025*(1-u)+.0004,z+dz); 
            for a in np.linspace(u0,u1,6)[:-1]: b_=a+(u1-u0)/5; M.quad([q(a,0),q(b_,0),q(b_,.0032),q(a,.0032)],(0,1,0),PLAIN,(.22,.19,.16))
    return M
def bowl(r=.13,h=.062,col=(.62,.47,.36)):
    M=Part(4); M.trace=False; turned(M,[(0,.004),(r*.42,.004),(r*.46,0),(r*.52,.004),(r*.80,h*.42),(r*.97,h*.86),(r,h),(r*.975,h+.002),(r*.945,h*.93),(r*.74,h*.45),(r*.4,.014),(0,.010)],52,mat=BOARD,col=col,sharp=(1,),tile=.30); return M
def apple(col,seed=0,s=.036):
    M=Part(seed); M.trace=False; r=M.rng; n=22; pr=spline([(0,-.72),(.30,-.86),(.70,-.62),(.98,-.05),(.92,.48),(.58,.80),(.22,.74),(.05,.52),(0,.50)],5); a=np.linspace(0,2*np.pi,n+1); V=[];C=[]; lob=.03*r.uniform(.6,1.2); c2=np.array([.52,.42,.10]); 
    for i,(x,y) in enumerate(pr):
        for q in a: k=1+lob*np.cos(q*5+1)*(1-abs(y)*.4); V.append((x*np.cos(q)*k,y,x*np.sin(q)*k)); f=np.clip(.5+.5*np.sin(q*1+2)+.35*np.sin(q*7+y*3)*.4+(.3 if y>.6 else 0),0,1); C.append(np.array(col)*(1-f*.45)+c2*f*.45)
    V=np.array(V)*s; w=n+1; F=[(i*w+j,(i+1)*w+j,i*w+j+1) for i in range(len(pr)-1) for j in range(n)]+[(i*w+j+1,(i+1)*w+j,(i+1)*w+j+1) for i in range(len(pr)-1) for j in range(n)]; V+=[0,.86*s,0]; N=blob(None,np.array(F),V); q=(N*(V-[0,.86*s,0])).sum(1); N*=np.where(q<0,-1,1)[:,None]*1. if q.sum()<0 else 1; M.add(V,N,np.c_[np.tile(a/6.28*3,len(pr)),np.repeat(pr[:,1],w)],F,GLAZE,np.array(C)); wire(M,[(0,1.38*s,0),(.05*s,1.62*s,0),(.20*s,1.95*s,.03*s)],[.0014,.0010,.0015],BARK_OAK,(.7,.6,.5),6,4); return M
def candle(h=.10,holder=True):
    M=Part(6); M.trace=False; b=.0
    if holder: turned(M,[(0,.002),(.045,.002),(.052,.0),(.0545,.004),(.052,.010),(.044,.0065),(.020,.0062),(.016,.010),(.0145,.030),(.0175,.036),(.0125,.037),(.0120,.02),(0,.02)],40,mat=IRON,col=(.50,.35,.14),sharp=(1,)); wire(M,[(.050,.006,0),(.066,.010,0),(.074,.022,0),(.066,.034,0),(.056,.028,0)],.0026,IRON,(.50,.35,.14),8,6,1.6); b=.022
    turned(M,[(0,b),(.0108,b),(.0110,b+h*.6),(.0104,b+h-.003),(.0085,b+h),(.0060,b+h-.0035),(0,b+h-.005)],26,mat=GLAZE,col=(.92,.84,.66)); wire(M,[(0,b+h-.006,0),(.0006,b+h+.004,0),(.0022,b+h+.0085,0)],.0009,PLAIN,(.03,.025,.02),6,3); return M
def jar(r=.045,h=.12,col=(.40,.24,.15),lid=(.55,.42,.32)):
    M=Part(7); M.trace=False; turned(M,[(0,.002),(r*.80,.002),(r*.86,0),(r*.96,.010),(r*1.0,h*.45),(r*.94,h*.80),(r*.72,h*.93),(r*.74,h)],40,mat=GLAZE,col=col,sharp=(1,)); turned(M,[(r*.80,h),(r*.80,h+.010),(r*.70,h+.016),(r*.16,h+.018),(r*.14,h+.026),(r*.24,h+.034),(r*.14,h+.041),(0,h+.042)],36,mat=BOARD,col=lid,sharp=(1,),tile=.2); return M
def pot(r=.12,h=.17,col=(.60,.31,.19),soil=True):
    M=Part(8); turned(M,[(0,.002),(r*.62,.002),(r*.66,.0),(r*.70,.006),(r*.90,h*.74),(r*.92,h*.77)],44,mat=PAPER,col=col,sharp=(1,),tile=.30,k=3); turned(M,[(r*.92,h*.77),(r*1.0,h*.775),(r*1.03,h*.80),(r*1.03,h*.965),(r*1.0,h),(r*.93,h),(r*.90,h*.96),(r*.88,h*.85)],44,mat=PAPER,col=np.array(col)*1.04,tile=.30,k=3); M.lathe([(r*.89,h*.88),(r*.45,h*.90),(0,h*.895)],24,mat=LITTER,col=(.55,.42,.34),tile=.5); M.proxy((BOXV*np.array([r*.85,h/2,r*.85]))+[0,h/2,0],BOXF,PAPER,col); return M
def lamp(s=1.,hang=.25):
    """storm lantern: iron cage, bulged glass, a flame that can be seen"""
    M=Part(9); M.trace=False; I=(.13,.12,.115)
    turned(M,[(0,.0),(.056,.0),(.064,.003),(.066,.010),(.062,.030),(.050,.036),(.034,.040)],40,mat=IRON,col=I,sharp=(1,)); turned(M,[(.034,.040),(.026,.044),(.018,.052),(.013,.054),(.0,.054)],24,mat=IRON,col=(.42,.31,.13))
    pr=np.array(spline([(.036,.042),(.049,.066),(.054,.092),(.047,.124),(.034,.152),(.031,.166)],6)); g=np.exp(-((pr[:,1]-.088)/.032)**2)[:,None]; M.lathe(pr,32,mat=EMIT,col=np.array([1.,.56,.20])*(.22+.55*g)) # glass, warm where the flame stands behind it
    turned(M,[(.036,.164),(.044,.168),(.046,.176),(.036,.190),(.034,.204),(.042,.210),(.040,.216),(.018,.228),(.006,.231),(0,.231)],40,mat=IRON,col=I)
    for a in(0,np.pi):
        c,q=np.cos(a),np.sin(a); wire(M,[(.060*c,.020,.060*q),(.071*c,.060,.071*q),(.071*c,.140,.071*q),(.058*c,.186,.058*q),(.040*c,.206,.040*q)],.0030,IRON,I,8,6)
    for y in(.074,.112): r=.0535 if y<.09 else .0525; wire(M,[(r*np.cos(a),y,r*np.sin(a)) for a in np.linspace(0,2*np.pi,17)],.0011,IRON,I,6,2,cap=False)
    b=np.linspace(0,np.pi,9); wire(M,[(.071*np.cos(q),.190+.090*np.sin(q),0) for q in b],.0021,IRON,I,8,4)
    if hang: # hook and chain
        y=.280; n=int(hang/s/.021)
        for k in range(n): a=k*np.pi/2; wire(M,[(np.cos(a)*x,y+.012+z,np.sin(a)*x) for x,z in((.0,-.013),(.0058,-.006),(.0058,.006),(0,.013),(-.0058,.006),(-.0058,-.006),(0,-.013))],.0014,IRON,I,5,3,cap=False); y+=.021
    M.trace=True; M.proxy(BOXV*np.array([.055,.105,.055])+[0,.115,0],BOXF,EMIT,(1.,.6,.25),1.); return M
# ---------------------------------------------------------------- furniture
def leg(M,p0,h,r=.030,col=(1,1,1),mat=BOARD,n=28):
    """turned leg: square block at the top, beads and a long swell below"""
    x,_,z=p0; M.box((x,h-.055,z),(r*2.15,.11,r*2.15),mat=mat,col=col,b=.004,var=0,grain=1); turned(M,[(0,.0),(r*.52,.0),(r*.60,.006),(r*.62,.030),(r*.50,.050),(r*.56,.060),(r*.72,.12),(r*.90,h*.42),(r*.86,h*.62),(r*.62,h-.168),(r*.98,h-.158),(r*1.02,h-.150),(r*.98,h-.142),(r*.70,h-.134),(r*.72,h-.126),(r*1.0,h-.112),(r*1.0,h-.108)],n,(x,0,z),mat=mat,col=col,sharp=(1,),k=3); return M
def table(L=1.45,W=.86,H=.752,col=(1.12,1.10,1.06)):
    M=Part(31); t=.034; n=5; w=(W)/n; r=M.rng
    for k in range(n): M.box((0,H-t/2,-W/2+(k+.5)*w),(L-.18,t,w-.0022),mat=BOARD,col=col,b=.0032,var=.05,grain=0)
    for x in(-1,1): M.box((x*(L/2-.045),H-t/2,0),(.088,t,W+.004),mat=BOARD,col=np.array(col)*.95,b=.0045,var=.03,grain=2)
    for z in(-1,1): M.box((0,H-t-.046,z*(W/2-.085)),(L-.30,.092,.022),mat=BOARD,col=np.array(col)*.90,b=.003,grain=0)
    for x in(-1,1): M.box((x*(L/2-.125),H-t-.046,0),(.022,.092,W-.20),mat=BOARD,col=np.array(col)*.90,b=.003,grain=2)
    for x in(-1,1):
        for z in(-1,1): leg(M,(x*(L/2-.125),0,z*(W/2-.085)),H-t,.034,np.array(col)*.93)
    return M
def bent(M,a,b,depth,w,t,mat=BOARD,col=(1,1,1),n=8,up=(0,1,0),taper=1.):
    """board from a to b bowed by depth along its thickness; w measured along up"""
    a=np.asarray(a,float);b=np.asarray(b,float);u=np.asarray(up,float);d=b-a;L=np.linalg.norm(d);d/=L;u=u-d*(u@d);u/=np.linalg.norm(u);q=np.cross(d,u); n=max(2,int(round(n*Q))); s=np.linspace(0,1,n+1); C_=a+(b-a)*s[:,None]+q*(depth*4*s*(1-s))[:,None]; T_=np.gradient(C_,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);S_=np.cross(T_,u); hw=w/2*(1-(1-taper)*np.abs(2*s-1)**2.2); e=min(t*.28,.004); sec=[(-1,-1,1,0),(1,-1,1,0),(1,1,1,0),(-1,1,1,0)]
    ring=[(1,-1+0.),(1,1.),(-1,1.),(-1,-1.)]; V=[];N=[];U=[];F=[]; tl=TILE.get(mat,1.); o=M.rng.random(2)*5
    prof=[]; r_=e
    for (x,y),(nx,ny) in zip(((1,-1),(1,1),(1,1),(-1,1),(-1,1),(-1,-1),(-1,-1),(1,-1)),((1,0),(1,0),(0,1),(0,1),(-1,0),(-1,0),(0,-1),(0,-1))): prof.append((x,y,nx,ny))
    pts=[(1,-1,1,-.35),(1,1,1,.35),(1,1,.35,1),(-1,1,-.35,1),(-1,1,-1,.35),(-1,-1,-1,-.35),(-1,-1,-.35,-1),(1,-1,.35,-1)]
    # thickness along Q (x), width along u (y); small round on every edge
    P2=[(t/2,-1,-r_),(t/2,1,-r_),(t/2-r_,1,0),(-t/2+r_,1,0),(-t/2,1,-r_),(-t/2,-1,-r_),(-t/2+r_,-1,0),(t/2-r_,-1,0)]; m=8
    for i in range(n+1):
        for k,(x,y,ins) in enumerate(P2):
            V.append(C_[i]+S_[i]*x+u*(y*(hw[i]+ins))); nx,ny=pts[k][2:]; v=S_[i]*nx+u*ny; N.append(v/np.linalg.norm(v)); U.append(((y*hw[i] if k in(0,1,4,5) else x)/tl+o[0],s[i]*L/tl+o[1]))
    for i in range(n):
        for k in range(m): k2=(k+1)%m; A,B,C2,D=i*m+k,i*m+k2,(i+1)*m+k,(i+1)*m+k2; F+=[(A,B,C2),(B,D,C2)]
    M.add(V,N,U,F,mat,col)
    for i,sg in((0,-1),(n,1)): M.add([V[i*m+k] for k in range(m)],np.tile(T_[i]*sg,(m,1)),[U[i*m+k] for k in range(m)],[(0,k,k+1) for k in range(1,m-1)],mat,np.asarray(col)*.8)
    return M
def ladder_chair(rock=False,col=(1.0,.92,.84),arms=None,cushion=None):
    """turned posts, bowed slats, woven rush seat; faces +z"""
    M=Part(5); w,d=.46,.43; hs=.445; arms=rock if arms is None else arms; up=.075 if rock else 0.; T1=lambda P,r,n=20:wire(M,P,r,BOARD,col,n,6)
    for x in(-1,1):
        bk=[(x*w*.43,up,-d*.46),(x*w*.44,.24+up,-d*.48),(x*w*.45,hs+up,-d*.50),(x*w*.46,.74+up,-d*.62),(x*w*.47,1.02+up,-d*.80)]; T1(bk,[.0135,.0175,.0185,.0170,.0125]); q=np.array(bk[-1]); turned(M,[(.0125,-.004),(.0165,.006),(.0095,.014),(.0135,.026),(.0110,.040),(0,.047)],20,q,rx(-.30),BOARD,col,k=4)
        hf=.665+up if arms else hs+.016+up; T1([(x*w*.50,up,d*.50),(x*w*.50,.22+up,d*.50),(x*w*.50,hf,d*.50)],[.0130,.0185,.0165] if arms else [.0130,.0185,.0190])
        if not arms: turned(M,[(.0190,0),(.0170,.007),(.0,.010)],20,(x*w*.50,hf-.001,d*.50),mat=BOARD,col=col)
        for y in(.13,.27): T1([(x*w*.435,y+up,-d*.47),(x*w*.48,y+up,0),(x*w*.50,y+up,d*.50)],[.0075,.0115,.0075],14)
        if arms: bent(M,(x*w*.455,.672+up,-d*.60),(x*w*.52,.680+up,d*.62),.0,.052,.020,BOARD,col,8,(1,0,0),1.1)
    for y in(.10,.20): T1([(-w*.50,y+up,d*.50),(0,y+up,d*.50),(w*.50,y+up,d*.50)],[.0080,.0120,.0080],14)
    T1([(-w*.435,.18+up,-d*.47),(0,.18+up,-d*.47),(w*.435,.18+up,-d*.47)],[.0080,.0115,.0080],14)
    for k,y in enumerate((.60,.735,.87)): z=-d*(.50+.30*((y-hs)/.575)**1.3); bent(M,(w*.445,y+up,z),(-w*.445,y+up,z),.028,.074+.010*k,.0095,BOARD,col,10,(0,1,-.18),.72)
    # rush seat: four woven triangles that dip towards the middle
    y=hs+up; c=[(-w*.455,-d*.50),(w*.455,-d*.50),(w*.50,d*.50),(-w*.50,d*.50)]
    for k in range(4):
        a,b=np.array(c[k]),np.array(c[(k+1)%4]); L=np.linalg.norm(b-a)
        def f(U,V,a=a,b=b):
            m=(a+(b-a)*U[...,None])*(1-V)[...,None]; r=np.clip(V*7,0,1); return np.stack([m[...,0],y+.0145*np.sin(r*np.pi/2)-.014*V,m[...,1]],-1)
        sheet(M,f,20,14,ROPE,(1.02,.98,.92),both=False,tile=.085)
        wire(M,[(a[0],y-.002,a[1]),((a[0]+b[0])/2,y-.002,(a[1]+b[1])/2),(b[0],y-.002,b[1])],.0155,ROPE,(.96,.92,.86),12,6,tile=.085)
    sheet(M,lambda U,V:np.stack([(U-.5)*w*.9,np.full(U.shape,y-.010),(.5-V)*d*.92],-1),2,2,ROPE,(.7,.66,.6),both=False,tile=.085)
    if cushion is not None: soft(M,(w*.86,.055,d*.86),(0,y+.036,0),mat=WOOL,col=cushion,e=.42,n=9,m=6,wr=.006,seed=3)
    if rock:
        for x in(-1,1): a=np.linspace(-.66,.62,13); R=1.05; bent_=[(x*w*.475,up+.006-R*(np.cos(q)-np.cos(.42))-.004,R*np.sin(q)*.62) for q in a]; wire(M,bent_,.0155,BOARD,col,14,3,1.7)
    M.trace=False; M.trace=True; M.proxy(BOXV*np.array([w*.5,.02,d*.5])+[0,y,0],BOXF,ROPE,(1,.95,.85)); M.proxy(BOXV*np.array([w*.46,.17,.010])+[0,.74+up,-d*.60],BOXF,BOARD,col)
    for x in(-1,1):
        for z in(-.48,.50): M.proxy(BOXV*np.array([.016,.22,.016])+[x*w*.48,.22+up,z*d],BOXF,BOARD,col)
    return M
def basket(r=.21,h=.26):
    M=Part(12); M.trace=False; n=26
    for k in range(int(h/.0165)): y=.010+k*.0165; q=r*(.84+.16*np.sin(min(y/h*1.9,1.57))); a=np.linspace(0,2*np.pi,n*2+1); M_=[(q*np.cos(t)*(1+.018*(1 if (i+k)%2 else -1)),y,q*np.sin(t)*(1+.018*(1 if (i+k)%2 else -1))) for i,t in enumerate(a)]; wire(M,M_,.0088,ROPE,(.80,.62,.44),6,1,cap=False,tile=.10)
    for t in np.linspace(0,2*np.pi,n,endpoint=False): wire(M,[(r*.84*np.cos(t),0,r*.84*np.sin(t)),(r*np.cos(t),h*.6,r*np.sin(t)),(r*np.cos(t),h,r*np.sin(t))],.0050,ROPE,(.62,.46,.32),5,3)
    a=np.linspace(0,2*np.pi,25); wire(M,[(r*1.0*np.cos(t),h,r*1.0*np.sin(t)) for t in a],.013,ROPE,(.86,.68,.48),8,2,cap=False,tile=.08); M.lathe([(r*.84,.006),(0,.006)],24,mat=ROPE,col=(.5,.4,.3),tile=.08)
    for s in(-1,1): wire(M,[(s*r,h-.02,-.07),(s*(r+.018),h+.055,-.045),(s*(r+.022),h+.075,0),(s*(r+.018),h+.055,.045),(s*r,h-.02,.07)],.0085,ROPE,(.86,.68,.48),8,5,tile=.08)
    M.trace=True; M.proxy(BOXV*np.array([r*.8,h/2,r*.8])+[0,h/2,0],BOXF,ROPE,(.8,.62,.44)); return M
def firewood(M,p,L,r,yaw,rng,split=True,bark=BARK_OAK,char=0.):
    """a split billet: bark on the round side, pale wood on the two cut faces"""
    c,s=np.cos(yaw),np.sin(yaw); n=9; a=np.linspace(-.95,.95,n) if split else np.linspace(0,2*np.pi,2*n); R0=np.array([[c,0,s],[0,1,0],[-s,0,c]]); roll=rng.uniform(0,6.28); J=lambda x,y:(x*np.cos(roll)-y*np.sin(roll),x*np.sin(roll)+y*np.cos(roll)); bend=rng.normal(0,.02); m=5; T_=np.linspace(-.5,.5,m); k=1-char
    def add(sec,mat,col,tile):
        V=[];U=[];F=[]; w=len(sec)
        for i,t in enumerate(T_):
            for x,y in sec: q=1+.05*np.sin(t*9+x*30); X,Y_=J(x*q,y*q); V.append((X,Y_+bend*np.cos(t*3)*4*r,t*L)); 
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(sec),axis=0),axis=1))]; U=[(l[j]/tile,t*L/tile) for t in T_ for j in range(w)]; F=[(i*w+j,i*w+w+j,i*w+j+1) for i in range(m-1) for j in range(w-1)]+[(i*w+j+1,i*w+w+j,i*w+w+j+1) for i in range(m-1) for j in range(w-1)]; V=np.array(V); N=blob(None,np.array(F),V); o=(N*(V*[1,1,0])).sum(); N=N if o>0 else -N; M.add(V@R0.T+np.asarray(p,float),N@R0.T,U,F,mat,col)
    if split:
        arc=[(r*np.cos(t+np.pi/2),r*np.sin(t+np.pi/2)-r*.35) for t in a]; add(arc,bark,np.array((1,1,1))*k,.55); tip=(rng.normal(0,.1)*r,-r*.72); add([arc[-1],tuple((np.array(arc[-1])+tip)/2+rng.normal(0,.03,2)*r),tip],LOGW,np.array((1.05,1.0,.92))*k,.6); add([tip,tuple((np.array(arc[0])+tip)/2+rng.normal(0,.03,2)*r),arc[0]],LOGW,np.array((1.05,1.0,.92))*k,.6); ring=arc+[tip]
    else: ring=[(r*np.cos(t),r*np.sin(t)) for t in a]; add(ring,bark,np.array((1,1,1))*k,.55)
    for sg in(-1,1):
        q=[J(x,y) for x,y in ring]; V=np.array([(np.mean([a_[0] for a_ in q]),np.mean([a_[1] for a_ in q]),sg*L/2)]+[(x,y+0*bend,sg*L/2) for x,y in q]); V[1:,1]+=bend*np.cos(1.5)*4*r; V[0,1]+=bend*np.cos(1.5)*4*r; U=[(.5,.5)]+[(.5+x/r*.42,.5+y/r*.42) for x,y in ring]; M.add(V@R0.T+np.asarray(p,float),np.tile(np.array([0,0,sg])@R0.T,(len(V),1)),U,[(0,1+i,1+(i+1)%len(q)) for i in range(len(q))],ENDGRAIN,np.array((1,1,1))*k)
    return M
