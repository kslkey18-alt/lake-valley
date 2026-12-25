"""The lake cabin, inside and out. Local frame: x along the ridge, +z the porch side, y=0 at the terrace."""
import numpy as np
from build import *
from homeware import *; import homeware as HW
HONEY=(1.02,.95,.86); DARK=(.62,.50,.40); GREY=(.92,.92,.90); TRIM=(.66,.63,.56); GREEN=(.115,.20,.155)
W2,D2,FL,WH,RH=3.5,2.7,.46,2.42,1.95
def spans(a,b,holes):
    out=[(a,b)]
    for h0,h1 in holes: out=[q for s in out for q in ((s[0],min(s[1],h0)),(max(s[0],h1),s[1])) if q[1]-q[0]>.12]
    return out
def window(M,c,w,h,R,sh=True,box=True):
    """frame, mullions, glass, shutters, sill and flower box; local z faces outwards"""
    P=Part(3); t=.075
    for x in(-1,1): P.box((x*(w/2+t/2),0,.02),(t,h+2*t,.26),mat=PAINT,col=TRIM,b=.01)
    for y in(-1,1): P.box((0,y*(h/2+t/2),.02),(w,t,.26),mat=PAINT,col=TRIM,b=.01)
    P.box((0,-h/2-t-.02,.12),(w+.34,.045,.22),mat=PAINT,col=TRIM,b=.012); P.box((0,h/2+t+.03,.08),(w+.30,.05,.16),mat=PAINT,col=TRIM,b=.012)
    P.box((0,0,.03),(.032,h,.035),mat=PAINT,col=TRIM,b=.006); 
    for y in(-.17,.17): P.box((0,y*h,.03),(w,.028,.035),mat=PAINT,col=TRIM,b=.006)
    P.trace=False; P.quad([(-w/2,-h/2,.03),(w/2,-h/2,.03),(w/2,h/2,.03),(-w/2,h/2,.03)],(0,0,1),GLASS,(1.0,.62,.30)); P.trace=True
    if sh:
        for x in(-1,1):
            sx=x*(w/2+t+.055+w*.22)
            for k in range(3): P.box((sx+(k-1)*w*.145,0,.135),(w*.138,h+.08,.028),mat=PAINT,col=GREEN,b=.006,var=.05,px=k==1)
            for y in(-.32,.32): P.box((sx,y*h,.157),(w*.42,.07,.022),mat=PAINT,col=GREEN,b=.005,px=False)
    if box:
        P.box((0,-h/2-.27,.24),(w+.10,.20,.22),col=(.80,.62,.46),b=.012); r=np.random.default_rng(int(abs(c[0]*10+c[2]*7))+1)
        P.trace=False
        for i in range(34): plantlet(P,(r.uniform(-w/2,w/2),-h/2-.17,.24+r.uniform(-.07,.08)),r)
        P.trace=True
    return M.put(P,R,c)
def plantlet(P,p,r):
    if LOD and r.random()<.6: return
    p=np.asarray(p,float); h=r.uniform(.10,.24); q=p+np.array([r.normal(0,.05),h,r.uniform(-.02,.13)]); P.path([p,(p+q)/2+[0,.02,0],q],.004,BLOOM,(.10,.20,.05),3)
    for k in range(3): a=r.uniform(0,6.28); t=r.uniform(.2,.9); b=p+(q-p)*t; d=np.array([np.cos(a),.35,np.sin(a)]); s=np.array([-d[2],0,d[0]])*.016; P.quad([b-s*.3,b+s*.3,b+d*.055+s,b+d*.055-s],None,BLOOM,(.13,.24,.06))
    if r.random()<.8:
        c=[(.75,.10,.08),(.82,.30,.42),(.85,.80,.76),(.70,.14,.35)][r.integers(4)]; n=5; a0=r.uniform(0,6); ax=np.array([r.normal(0,.4),1,r.uniform(.1,.9)]); ax/=np.linalg.norm(ax); u=np.cross(ax,[1,0,.2]); u/=np.linalg.norm(u); v=np.cross(ax,u); s=r.uniform(.018,.028)
        for k in range(n): a=a0+k*2*np.pi/n; d=u*np.cos(a)+v*np.sin(a); e=u*-np.sin(a)+v*np.cos(a); P.quad([q-e*.3*s,q+e*.3*s,q+d*s+e*.55*s+ax*.3*s,q+d*s-e*.55*s+ax*.3*s],ax+d*.3,BLOOM,c)
LOD=0
def shingles(M,a,b,c,d,rows,wm=.29,col=(1.05,1.0,.95),seed=0,t=.020,moss=.25):
    """a-b eave edge left to right, c-d ridge edge (c above a)"""
    if LOD: wm=1.5; rows=max(4,rows*2//3)
    r=np.random.default_rng(seed); a,b,c,d=[np.asarray(q,float) for q in(a,b,c,d)]; n=np.cross(b-a,c-a); n/=np.linalg.norm(n); n=n if n[1]>0 else -n
    M.proxy([a-n*.05,b-n*.05,d-n*.05,c-n*.05,a+n*.02,b+n*.02,d+n*.02,c+n*.02],[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(3,7,6),(3,6,2),(0,4,7),(0,7,3),(1,2,6),(1,6,5)],SHAKE,col)
    M.trace=False
    M.quad([a-n*.03,b-n*.03,d-n*.03,c-n*.03],-n,PLANK,(.62,.56,.50),uv=((0,0),(0,np.linalg.norm(b-a)),(np.linalg.norm(c-a),np.linalg.norm(b-a)),(np.linalg.norm(c-a),0)))
    for i in range(rows):
        t0=i/rows;t1=min(1.,(i+1.35)/rows); p0=a+(c-a)*t0;p1=b+(d-b)*t0;q0=a+(c-a)*t1;q1=b+(d-b)*t1; L=np.linalg.norm(p1-p0); x=-r.random()*wm
        while x<L:
            w=wm*r.uniform(.6,1.35); x0=max(x+.004,0);x1=min(x+w-.004,L); x+=w
            if x1-x0<.04: continue
            j=r.uniform(-.018,.018); f=lambda s,u:(p0+(p1-p0)*s/L)*(1-u)+(q0+(q1-q0)*s/L)*u; lift=n*(t+r.uniform(0,.010)); A,B,C,D=f(x0,j),f(x1,j+r.uniform(-.01,.01)),f(x1,1),f(x0,1); k=r.uniform(.72,1.22)*np.array([1,r.uniform(.95,1.02),r.uniform(.90,1.05)])*np.array(col); 
            if r.random()<moss*(1-t0*.6): k=k*np.array([.70,.92,.52])
            o=r.random(2)*5; l=np.linalg.norm(D-A); T_=TILE[SHAKE]; uv=((o[0],o[1]),(o[0]+(x1-x0)/T_,o[1]),(o[0]+(x1-x0)/T_,o[1]+l/T_),(o[0],o[1]+l/T_)); e=(A-D)/l; top=[A+lift,B+lift,C+n*.004,D+n*.004]; M.quad(top,n,SHAKE,k,uv); M.quad([A-n*.004,B-n*.004,B+lift,A+lift],e,SHAKE,k*.55,((o[0],0),(o[0]+x1-x0,0),(o[0]+x1-x0,.03),(o[0],.03)))
            if r.random()<.5: s_=(B-A)/np.linalg.norm(B-A); M.quad([A-n*.004,A+lift,D+n*.004,D],-s_,SHAKE,k*.6)
    M.trace=True
def lantern(M,p,s=1.,hang=.25,seed=0):
    return M.put(lamp(s,hang),p=p,scale=s)
def chair(M,p,yaw,rock=False,col=(1.0,.92,.84),cushion=None): return M.put(ladder_chair(rock,col,cushion=cushion),ry(yaw),p)
def potted(M,p,s=1.,seed=0,flower=True):
    P=pot(); r=np.random.default_rng(seed); P.trace=False
    for i in range(30): plantlet(P,(r.normal(0,.042),.148,r.normal(0,.042)-.02),r)
    return M.put(P,p=p,scale=s)
def hearth(r,roof=None):
    """the fireplace, seen from the room: x points out of the room, opening towards -x. Fire, grate and logs stand inside the box"""
    M=Part(77); Z=.80; F0,F1=3.255,3.93; oz,oy=.46,.80; top=3.95; roof=roof or (lambda z:FL+WH+.10+RH+.10-RH/(D2+.12)*abs(z)-.07)
    BR=(.17,.10,.078); SOOT=np.array((.024,.022,.021))
    # mortar core with the opening left free
    for sg in(-1,1): M.box(((F0+4.0)/2+.012,FL+top/2,sg*(oz+Z)/2),(4.0-F0-.0,top,Z-oz-.03),mat=MORTAR,col=(.62,.58,.52),b=.01,var=0,grain=1)
    M.box(((F0+4.0)/2+.012,FL+(oy+top)/2,0),(4.0-F0,top-oy-.02,2*oz+.2),mat=MORTAR,col=(.62,.58,.52),b=.01,var=0,grain=1)
    # lintel and jambs in cut stone, the rest rubble in rough courses
    hewn(M,(F0+.02,FL+oy+.115,0),(.17,.23,1.30),rng=r,rough=.007,rd=.022,sub=4,col=(1.06,1.03,.98))
    for sg in(-1,1):
        y=FL+.055
        for h in(.25,.27,.225): hewn(M,(F0+.055,y+h/2,sg*(oz+.105+r.uniform(-.012,.012))),(.24,h-.010,.22),rng=r,rough=.007,rd=.020,col=(1.04,1.0,.95)); y+=h
    def course(y0,y1,z0,z1,x,face,dep=.13):
        y=y0
        while y<y1-.05:
            h=r.uniform(.12,.21); h=y1-y if y1-y-h<.10 else h; z=z0
            while z<z1-.03:
                w=r.uniform(.15,.34); w=z1-z if z1-z-w<.10 else w; zc=max(abs(z),abs(z+w)) if face=='x' else abs(x)
                if y+h>roof(zc): z+=w; continue
                if face=='x': hewn(M,(x+r.uniform(-.014,.010),y+h/2,z+w/2),(dep,h-.013,w-.013),rng=r,rough=.010,rd=.034,sub=3 if y<FL+2.2 else 1,skip=((0,1),))
                else: hewn(M,(z+w/2,y+h/2,x+r.uniform(-.010,.010)*face),(w-.013,h-.013,dep),rng=r,rough=.010,rd=.034,sub=1,skip=((2,-face),))
                z+=w
            y+=h
    for sg in(-1,1): course(FL+.05,FL+oy+.235,min(sg*(oz+.215),sg*Z),max(sg*(oz+.215),sg*Z),F0+.03,'x')
    course(FL+oy+.235,FL+1.165,-Z,Z,F0+.03,'x'); course(FL+1.30,FL+4.45,-Z,Z,F0+.03,'x')
    for sg in(-1,1): course(FL+.0,FL+4.0,F0+.09,3.56,sg*(Z-.03),sg)
    # the box: brick cheeks that narrow towards the back, black above the fire
    def bricks(p0,p1,y0,y1,n,lean=0.):
        p0,p1=np.array(p0,float),np.array(p1,float); L=np.linalg.norm(p1-p0); d=(p1-p0)/L; yw=np.arctan2(-d[1],d[0]); k=int(round(L/.215)); rows=int((y1-y0)/.0725)
        q=(p0+p1)/2; M.box((q[0]-n[0]*.055,(y0+y1)/2,q[1]-n[1]*.055),(L+.08,y1-y0,.06),R=ry(yw),mat=MORTAR,col=(.05,.045,.042),b=.002,var=0)
        for j in range(rows):
            for i in range(k+1):
                a=(i-(.5 if j%2 else 0))*L/k; b=a+L/k; a=max(a,0);b=min(b,L)
                if b-a<.03: continue
                c_=p0+d*(a+b)/2; f=np.clip((j*.0725)/.34,0,1); cc=np.array(BR)*(1-f)+SOOT*f; hewn(M,(c_[0]-n[0]*(.028-lean*j),y0+(j+.5)*.0725,c_[1]-n[1]*(.028-lean*j)),(b-a-.009,.0635,.055),R=ry(yw),mat=MORTAR,col=cc,rng=r,rough=.0025,rd=.007,sub=1,px=False,tile=.5,skip=((0,-1),(0,1)) if False else ())
    bricks((F1,-.36),(F1,.36),FL+.05,FL+oy+.12,(-1,0),.0012)
    for sg in(-1,1): n_=np.array([-.10,-sg*.995]); bricks((F0+.13,sg*(oz-.002)),(F1,sg*.36),FL+.05,FL+oy+.12,n_/np.linalg.norm(n_))
    M.box((3.62,FL+oy+.16,0),(.74,.05,1.0),mat=PLAIN,col=(.012,.011,.010),b=.002,var=0)
    # hearth: big flags running from the box out into the room
    M.box((3.35,FL+.012,0),(1.26,.05,1.92),mat=MORTAR,col=(.50,.46,.41),b=.004,var=0,grain=2)
    for x0,x1,zs in((2.735,3.02,(-.955,-.42,.10,.60,.955)),(3.02,3.30,(-.955,-.66,-.12,.36,.955)),(3.30,3.94,(-.47,.0,.47))):
        for z0,z1 in zip(zs[:-1],zs[1:]): hewn(M,((x0+x1)/2,FL+.027,(z0+z1)/2),(x1-x0-.011,.060,z1-z0-.011),rng=r,rough=.004,rd=.013,sub=4,col=(.92,.90,.87) if x1<3.5 else (.40,.37,.35))
    M.trace=False
    # ash and embers under an iron grate
    ash=lambda U,V:np.stack([3.40+.46*U,FL+.060+.030*np.sin(U*np.pi)*np.sin(V*np.pi)+.008*fbm(U*7,V*9,3,5),(V-.5)*.70],-1); sheet(M,ash,16,20,MORTAR,(.52,.50,.48),both=False)
    IR=(.085,.080,.080); xf=3.63
    for z in(-.235,.235):
        wire(M,[(xf-.20,FL+.056,z),(xf-.19,FL+.10,z),(xf-.17,FL+.128,z),(xf+.19,FL+.128,z),(xf+.20,FL+.10,z),(xf+.21,FL+.056,z)],.0105,IRON,IR,10,5); wire(M,[(xf-.175,FL+.125,z),(xf-.205,FL+.19,z),(xf-.215,FL+.27,z),(xf-.200,FL+.325,z)],[.011,.0095,.0085,.0080],IRON,IR,10,6); soft(M,(.034,.034,.034),(xf-.197,FL+.340,z),mat=IRON,col=(.40,.29,.12),e=1.,n=5,m=6)
    for x in np.linspace(-.14,.15,6): wire(M,[(xf+x,FL+.136,-.255),(xf+x,FL+.136,.255)],.0075,IRON,IR,8,2)
    LG=((xf+.075,FL+.200,.02,.50,.062,.05),(xf-.085,FL+.196,-.03,.46,.056,-.07),(xf-.005,FL+.292,.01,.44,.054,.34),(xf+.045,FL+.300,-.10,.34,.040,-.62))
    for x,y,z,L,q,a in LG: firewood(M,(x,y,z),L,q,a,r,char=.80 if y<FL+.25 else .62,bark=BARK_OAK)
    for k in range(46): # live coal: under the grate and in the seams between the logs
        up=k%3==0; z=r.uniform(-.21,.21); x=xf+r.uniform(-.13,.13); y=FL+(.235 if up else .082)+r.uniform(-.006,.012); s=r.uniform(.010,.024); soft(M,(s*1.5,s,s*1.2),(x,y,z),ry(r.uniform(0,3)),EMIT,np.array((1.,.27,.045))*r.uniform(.35,1.),e=.7,n=2,m=2)
    # crane and pot
    wire(M,[(F0+.20,FL+.62,-.40),(F0+.24,FL+.70,-.36),(F0+.30,FL+.735,-.20),(F0+.33,FL+.735,.02)],.0085,IRON,IR,8,6); wire(M,[(F0+.20,FL+.07,-.405),(F0+.20,FL+.74,-.405)],.0095,IRON,IR,8,2)
    # tools on a stand, basket of split wood
    tx,tz=3.02,.80; turned(M,[(0,.002),(.070,.002),(.076,.0),(.080,.008),(.050,.018),(.014,.028),(.010,.06),(.0085,.30),(.0085,.60),(.014,.62),(.010,.64),(.018,.665),(0,.685)],28,(tx,FL+.058,tz),mat=IRON,col=IR,k=3)
    for k,a in enumerate((0.3,2.4,4.5)):
        x,z=tx+.055*np.cos(a),tz+.055*np.sin(a); wire(M,[(x,FL+.60,z),(x,FL+.40,z),(x,FL+.24,z)],.0048,IRON,IR,8,2); turned(M,[(0,0),(.0085,.004),(.0095,.05),(.0070,.09),(.0100,.105),(0,.112)],14,(x,FL+.59,z),mat=IRON,col=(.38,.28,.12),k=3); wire(M,[(tx,FL+.665,tz),(x,FL+.665,z)],.0040,IRON,IR,6,2)
        if k==0: wire(M,[(x,FL+.25,z),(x,FL+.13,z),(x+.012,FL+.11,z),(x+.022,FL+.13,z)],.0050,IRON,IR,8,4)
        elif k==1: sheet(M,lambda U,V:np.stack([x+(U-.5)*.085,FL+.25-.14*V,z+.010*np.cos((U-.5)*3)+.012*V],-1),6,6,IRON,IR)
        else: soft(M,(.070,.075,.036),(x,FL+.175,z),mat=ROPE,col=(.42,.33,.22),e=.5,n=5,m=4)
    bx,bz=2.98,-.80
    B=basket(.20,.25); 
    for k in range(7): a=k*.9; firewood(B,(.075*np.cos(a)*(k>0),.17+.05*(k%3)+.03*(k>4),.075*np.sin(a)*(k>0)),.36+.05*r.random(),.036+.012*r.random(),a*1.3,r,bark=BARK_BIRCH if k%3==0 else BARK_OAK)
    M.trace=True; M.put(B,ry(.3),(bx,FL+.058,bz-.02))
    # mantel: one heavy beam on two corbels, and what has gathered on it
    my=FL+1.232; bent(M,(F0-.075,my,-1.02),(F0-.075,my,1.02),0.,.27,.125,BOARD,(.80,.74,.70),10,(1,0,0)); M.proxy(BOXV*np.array([.135,.062,1.02])+[F0-.075,my,0],BOXF,BOARD,(.80,.74,.70))
    for sg in(-1,1): hewn(M,(F0-.045,my-.125,sg*.70),(.16,.125,.13),rng=r,rough=.005,rd=.020)
    M.trace=False; mt=my+.0625; mx=F0-.10
    for z,h_ in((-.82,.125),(-.70,.085)): M.put(candle(h_),ry(1.2),(mx,mt,z))
    M.put(jar(.043,.115,(.32,.40,.36)),p=(mx+.02,mt,.52)); M.put(jar(.036,.085,(.62,.52,.36)),p=(mx,mt,.64)); M.put(mug((.33,.42,.47)),ry(-2.0),(mx+.01,mt,.76))
    x=0.; rb=np.random.default_rng(3)
    for w_,h_,t_,c_ in((.12,.175,.026,(.26,.07,.06)),(.13,.19,.034,(.08,.15,.13)),(.115,.165,.021,(.46,.33,.13)),(.125,.18,.030,(.10,.12,.22))): M.put(book(w_,h_,t_,c_),ry(-np.pi/2)@np.eye(3),(mx+.03 if False else mx-.05,mt,.36-x-t_/2)) if False else M.put(book(w_,h_,t_,c_),ry(0.),(mx-.055,mt,.36-x-t_/2)); x+=t_+.001
    # a small painting: the lake, seen from somewhere above
    P=Part(5); P.trace=False; w_,h_=.62,.42; 
    for sx,sy,L,a in((0,1,w_+.09,0),(0,-1,w_+.09,0),(1,0,h_,1),(-1,0,h_,1)): P.box((sx*(w_/2+.022),sy*(h_/2+.022),.012),((L,.045,.026) if a==0 else (.045,L,.026)),mat=BOARD,col=(.62,.50,.40),b=.007,var=.03)
    def scene(U,V):
        x_,y_=U,V; sky=np.stack([.42+.40*(1-y_),.55+.26*(1-y_),.66+.10*(1-y_)],-1); m1=.62+.16*np.sin(x_*5.+.6)+.07*np.sin(x_*13)+.03*np.sin(x_*31); m2=.50+.07*np.sin(x_*7+2)+.03*np.sin(x_*19); c=np.where((y_<m1)[...,None],np.array([.27,.33,.40])*(.8+.5*(y_[...,None]-.4)),sky); c=np.where((y_<m2)[...,None],np.array([.10,.17,.10]),c); lk=y_<.36; c=np.where(lk[...,None],np.array([.20,.33,.38])+np.array([.35,.24,.10])*np.exp(-((x_-.62)/.10)**2)[...,None]*(.6+.4*np.sin(y_*90))[...,None],c); c=np.where((y_<.13+.05*np.sin(x_*9))[...,None],np.array([.16,.20,.06])+.05*np.sin(x_*60+y_*40)[...,None],c); return np.clip(c,0,1)
    sheet(P,lambda U,V:np.stack([(U-.5)*w_,(V-.5)*h_,np.full(U.shape,.010)],-1),46,34,PAINT,both=False,cols=scene,tile=.18); M.put(P,ry(-np.pi/2),(F0-.045,FL+1.90,0)); M.trace=True
    return M,xf
def cabin(lod=0,inside=False):
    HW.Q=.42 if lod==0 else .2; M=Part(11); r=M.rng; lr=.128; step=.222; rows=11
    # stone footing
    for s,(a,b) in enumerate(((W2+.16,D2+.16),)):
        for sg in(-1,1):
            for x0 in np.arange(-a,a-.01,.52): w=min(.52,a-x0); M.box((x0+w/2,FL/2-.24,sg*b),(w-.015,FL+.30,.36+r.uniform(-.03,.05)),mat=MASONRY,tile=1.1,b=.035,grain=0,var=.10)
            for z0 in np.arange(-b,b-.01,.54): w=min(.54,b-z0); M.box((sg*a,FL/2-.24,z0+w/2),(.36+r.uniform(-.03,.05),FL+.30,w-.015),mat=MASONRY,tile=1.1,b=.035,grain=2,var=.10)
    # openings: front z=+D2: door and two windows; back: window; left x=-W2: window; right: fireplace
    door=(-.62,.42,0,2.06); wf=[(-2.72,-1.42,.92,1.92),(1.22,2.62,.92,1.92)]; wb=[(-1.9,-.6,.92,1.92),(.95,2.25,.92,1.92)]; wl=[(-.75,.75,.92,1.92)]
    for i in range(rows):
        for ax in(0,1):
            y=FL+.10+i*step+(0 if ax==0 else step/2); y0,y1=y-FL-lr*.7,y-FL+lr*.7
            for sg in(-1,1):
                L=(W2 if ax==0 else D2)+.34+r.uniform(-.03,.05); ho=[]
                src=([door]+wf if sg>0 else wb) if ax==0 else (wl if sg<0 else [(-.64,.64,-1,9)])
                for h in src:
                    if y1>h[2]-.02 and y0<h[3]+.02: ho.append((h[0]-.05,h[1]+.05))
                for a,b in spans(-L,L,ho):
                    if ax==0: M.log((a,y,sg*D2),(b,y,sg*D2),lr,LOGW,HONEY,14,wob=.014,rings=2)
                    else: M.log((sg*W2,y,a),(sg*W2,y,b),lr,LOGW,HONEY,14,wob=.014,rings=2)
    top=FL+WH+.10
    # gables: upright boards
    for sg in(-1,1):
        x0=-D2-.05
        while x0<D2+.05:
            w=r.uniform(.17,.25); x1=min(x0+w,D2+.05); h=lambda z:RH*(1-abs(z)/(D2+.15))+.02; hh=min(h(x0),h(x1)); mid=max(h(x0),h(x1)); M.box((sg*(W2+.02),top+(hh+mid)/4-.02,(x0+x1)/2),(.045,(hh+mid)/2+.06,x1-x0-.006),mat=PLANK,col=(.86,.82,.77),b=.006); x0=x1
        M.box((sg*(W2+.055),top+.03,0),(.07,.15,2*D2+.4),mat=PAINT,col=TRIM,b=.012); window(M,(sg*(W2+.06),top+.82,0),.55,.55,ry(sg*np.pi/2),False,False)
    # floor, ceiling beams, inner boards
    n=24
    fw=2*D2/n
    for k in range(n): # boards run the length of the room, butted here and there, right up to the logs
        z=-D2+(k+.5)*fw; x0=-W2; j=[x0,x0+r.uniform(1.4,3.2)]; j+=[j[-1]+r.uniform(2.0,3.4)]; j=[q for q in j if q<W2-.8]+[W2]
        for a_,b_ in zip(j[:-1],j[1:]): M.box(((a_+b_)/2,FL-.022,z),(b_-a_-.0025,.044,fw-.0035),mat=PLANK,col=(.86,.82,.77),b=.0035,var=.09)
    if lod==0:
        for sg in(-1,1): # skirting closes the corner
            M.box((sg*(W2-.105),FL+.062,0),(.026,.124,2*D2-.25),mat=PLANK,col=(.70,.62,.54),b=.006,grain=2) if sg<0 else [M.box((W2-.105,FL+.062,q*(.80+D2-.125)/2),(.026,.124,D2-.125-.80),mat=PLANK,col=(.70,.62,.54),b=.006,grain=2) for q in(-1,1)]
            [M.box(((a_+b_)/2,FL+.062,sg*(D2-.112)),(b_-a_,.124,.026),mat=PLANK,col=(.70,.62,.54),b=.006,grain=0) for a_,b_ in(((-W2+.12,W2-.12),) if sg<0 else ((-W2+.12,-.71),(.51,W2-.12)))]
    for x in(-2.4,-.8,.8,2.4): M.log((x,top+.02,-D2-.1),(x,top+.02,D2+.1),.095,LOGW,(.92,.88,.82),8)
    # main roof
    ov=.55; ex=W2+.62; ridge=top+RH+.10; sl=RH/(D2+.12)
    ze=D2+ov; ye=ridge-sl*ze
    shingles(M,(-ex,ye,ze),(ex,ye,ze),(-ex,ridge,0),(ex,ridge,0),14,seed=1); shingles(M,(ex,ye,-ze),(-ex,ye,-ze),(ex,ridge,0),(-ex,ridge,0),14,seed=2,moss=.55)
    for sg in(-1,1):
        for z in(-1,1): M.beam((sg*(ex+.01),ye-.10,z*(ze+.02)),(sg*(ex+.01),ridge-.09,0),.045,.20,mat=PAINT,col=TRIM,bev=.01)
        for x in np.linspace(-ex+.2,ex-.2,9): M.beam((x,ye-.115,sg*ze*.985),(x,ye-.115+sl*.75,sg*(ze*.985-.75)),.07,.12,mat=PLANK,col=(.80,.75,.70),px=False)
    for x0 in np.arange(-ex,ex-.05,.34):
        for sg in(-1,1): M.beam((x0,ridge+.025,sg*.075),(x0+.35,ridge+.033,sg*.075),.17,.022,up=(0,1,sg*sl*.9),mat=SHAKE,col=(1.0,.95,.90),px=False)
    # porch
    pz=D2+2.35; pw=W2+.2
    for k in range(17): z=D2+.20+(k+.5)*(2.2/17); M.box((0,FL-.03,z),(2*pw,.045,2.2/17-.010),col=(1.0,.97,.92),b=.006,tile=1.1,var=.10)
    M.box((0,FL-.17,pz-.02),(2*pw,.24,.05),col=(.92,.88,.84)); 
    for sg in(-1,1): M.box((sg*(pw-.02),FL-.17,D2+1.3),(.05,.24,2.15),col=(.92,.88,.84))
    px_=[-pw+.12,-1.15,1.0,pw-.12]; py=top+.02-.26
    for x in px_: M.log((x,-.25,pz-.12),(x,py,pz-.12),.082,LOGW,(.98,.94,.88),10,r1=.074,tile=.9); M.box((x,-.06,pz-.12),(.30,.34,.30),mat=MASONRY,b=.03,tile=1.1)
    M.log((-pw-.25,py+.05,pz-.12),(pw+.25,py+.05,pz-.12),.09,LOGW,(.98,.94,.88),10)
    for x in px_:
        for sg in(-1,1):
            if abs(x+sg*.42)<pw: M.log((x,py-.42,pz-.12),(x+sg*.40,py+.02,pz-.12),.042,LOGW,(.96,.92,.86),7)
    for a,b in((px_[0],px_[1]),(px_[2],px_[3])):
        for y in(FL+.20,FL+.86): M.log((a,y,pz-.12),(b,y,pz-.12),.042,LOGW,(.98,.94,.88),7)
        for x in np.linspace(a,b,int((b-a)/.17)+2)[1:-1]: M.log((x,FL+.20,pz-.12),(x,FL+.86,pz-.12),.017,LOGW,(.98,.94,.88),5,wob=0,rings=2,cap=False)
    for sg in(-1,1):
        for y in(FL+.20,FL+.86): M.log((sg*(pw-.12),y,D2+.12),(sg*(pw-.12),y,pz-.12),.042,LOGW,(.98,.94,.88),7)
        for z in np.linspace(D2+.12,pz-.12,13)[1:-1]: M.log((sg*(pw-.12),FL+.20,z),(sg*(pw-.12),FL+.86,z),.017,LOGW,(.98,.94,.88),5,wob=0,rings=2,cap=False)
    pex=pw+.35; y0=py+.12; y1=ye+.02+.10; z0=pz+.42; z1=D2+.30
    shingles(M,(-pex,y0,z0),(pex,y0,z0),(-pex,y1+.12,z1),(pex,y1+.12,z1),9,seed=3)
    for x in np.linspace(-pex+.15,pex-.15,10): M.beam((x,y0-.07,z0-.03),(x,y1+.04,z1),.06,.10,mat=PLANK,col=(.82,.77,.72),px=False)
    for x in(-pex,pex): M.beam((x,y0-.06,z0),(x,y1+.05,z1),.04,.16,mat=PAINT,col=TRIM)
    M.beam((-pex,y0-.06,z0+.015),(pex,y0-.06,z0+.015),.03,.14,mat=PAINT,col=TRIM)
    # steps
    for k in range(3): M.box((-.08,FL-.10-.155*k-.02,pz+.12+.29*k),(1.55,.055,.33),col=(.95,.92,.88),b=.01); 
    for sg in(-1,1): M.beam((-.08+sg*.70,FL-.12,pz),(-.08+sg*.70,-.12,pz+.86),.06,.20,col=(.90,.86,.82))
    # door, open inwards
    dx=(door[0]+door[1])/2; dw=door[1]-door[0]
    for x in(door[0]-.045,door[1]+.045): M.box((x,FL+1.03,D2),(.09,2.14,.33),mat=PAINT,col=TRIM,b=.012)
    M.box((dx,FL+2.11,D2),(dw+.24,.10,.33),mat=PAINT,col=TRIM,b=.012); M.box((dx,FL+.012,D2),(dw,.03,.30),mat=PLANK,col=(.8,.74,.68))
    Dr=Part(21); 
    for k in range(6): Dr.box((dw/6*(k+.5),1.01,0),(dw/6-.004,2.0,.045),mat=PAINT,col=(.10,.20,.215),b=.006,var=.05)
    Dr.box((dw/2,1.01,-.006),(dw-.012,1.985,.018),mat=PAINT,col=(.09,.18,.19),b=.001,var=0)
    for y in(.30,1.0,1.72): Dr.box((dw/2,y,-.035),(dw-.06,.12,.026),mat=PAINT,col=(.10,.20,.215),b=.006)
    Dr.beam((.08,.36,-.036),(dw-.08,.96,-.036),.11,.024,up=(0,0,1),mat=PAINT,col=(.10,.20,.215)); 
    for sz in(-1,1): turned(Dr,[(0,0),(.026,0),(.028,.003),(.026,.006),(.011,.008),(.010,.030),(.020,.038),(.0275,.052),(.024,.066),(.010,.073),(0,.074)],26,(dw-.075,1.0,sz*.022),rx(sz*np.pi/2),IRON,(.42,.30,.12),k=3); Dr.box((dw-.075,.90,sz*.0245),(.034,.075,.004),mat=IRON,col=(.40,.29,.12),b=.0015)
    for y in(.30,1.72): wire(Dr,[(0,y,.026),(.10,y,.026),(dw*.62,y,.0255),(dw*.68,y+.018,.0255)],[.013,.013,.009,.004],IRON,(.10,.095,.09),6,3,.28); [soft(Dr,(.012,.012,.008),(x_,y,.030),mat=IRON,col=(.14,.13,.12),e=1.,n=2,m=2) for x_ in(.07,.24,.42)]
    M.put(Dr,ry(np.pi*.56),(door[0]+.01,FL+.02,D2-.06))
    for w in wf: window(M,((w[0]+w[1])/2,FL+(w[2]+w[3])/2,D2+.02),w[1]-w[0]-.10,w[3]-w[2]-.10,np.eye(3))
    for w in wb: window(M,((w[0]+w[1])/2,FL+(w[2]+w[3])/2,-D2-.02),w[1]-w[0]-.10,w[3]-w[2]-.10,ry(np.pi))
    for w in wl: window(M,(-W2-.02,FL+(w[2]+w[3])/2,0),w[1]-w[0]-.10,w[3]-w[2]-.10,ry(-np.pi/2))
    # chimney: rubble round a mortar core outside; the fireplace itself is its own model
    cx=W2+.36; ceil_=lambda z:ridge-sl*abs(z)-.07
    CH=Part(13); stone_=(lambda c,s_,**k:hewn(CH,c,s_,**k)) if lod==0 else (lambda c,s_,**k:CH.box(c,s_,mat=MASONRY,b=.02,px=False,var=.10,grain=int(np.argmax(s_))))
    def stones(cx,cz,wx,wz,y0,y1,inner=False):
        y=y0; xa=4.0 if inner else cx-wx/2+.045; xb=cx+wx/2-.045; CH.box(((xa+xb)/2,(y0+y1)/2,cz),(xb-xa,y1-y0-.02,wz-.09),mat=MORTAR,col=(.60,.56,.50),b=.01,var=0,grain=1)
        while y<y1-.02:
            h=min(r.uniform(.17,.26),y1-y); h=y1-y if y1-y-h<.10 else h
            for sg in(-1,1):
                x=-wx/2+(.10 if inner else 0)
                while x<wx/2-.02: w=min(r.uniform(.20,.38),wx/2-x); w=wx/2-x if wx/2-x-w<.12 else w; stone_((cx+x+w/2,y+h/2,cz+sg*(wz/2-.07+r.uniform(-.012,.014))),(w-.014,h-.014,.16),rng=r,rough=.012,rd=.036,sub=1,px=False,skip=((2,-sg),)); x+=w
                if inner and sg<0: continue
                z=-wz/2+.1
                while z<wz/2-.12: w=min(r.uniform(.20,.38),wz/2-.1-z); w=wz/2-.1-z if wz/2-.1-z-w<.12 else w; stone_((cx+sg*(wx/2-.07+r.uniform(-.012,.014)),y+h/2,cz+z+w/2),(.16,h-.014,w-.014),rng=r,rough=.012,rd=.036,sub=1,px=False,skip=((0,-sg),)); z+=w
            y+=h
    stones(cx+.06,0,.76,1.62,-.25,FL+1.55,True); stones(cx+.08,0,.66,1.05,FL+1.55,ridge-.55); stones(cx+.08,0,.60,.80,ridge-.55,ridge+.62)
    stone_((cx+.08,ridge+.67,0),(.82,.10,1.02),rng=r,rough=.006,rd=.02,sub=3)
    for z_,h_ in((-.18,.36),(.20,.30)): turned(CH,[(.105,0),(.128,.015),(.120,.05),(.114,h_-.10),(.128,h_-.07),(.136,h_-.05),(.136,h_-.015),(.128,h_),(.106,h_),(.098,h_-.03),(.094,.1)],28 if not lod else 10,(cx+.08,ridge+.715,z_),mat=PAPER,col=(.50,.26,.17),px=True,k=2)
    if lod==0:
        OUT=M; M=Part(12); M.trace=True; HW.Q=.75
        HB,FIRE_X=hearth(np.random.default_rng(41)); SM=Part(99); SM.trace=False; HW.Q=.55
        # furniture
        M.put(table(),ry(.12),(1.25,FL,-1.35)); chair(M,(.82,FL,-.66),2.75); chair(M,(1.62,FL,-2.14),.12); TT=lambda x,z:(np.array([1.25,FL+.752,-1.35])+ry(.12)@np.array([x,0,z])); ty=ry(.12)
        HW.Q=.8 # a linen runner that hangs over both ends
        def run_(U,V):
            L=1.45/2; dr=.20; s_=(U-.5)*2*(L+dr); o=np.maximum(np.abs(s_)-L,0); x=np.sign(s_)*(np.minimum(np.abs(s_),L)+np.where(o>0,.010+.004*np.sin(V*15),0)); y=.0022-np.maximum(o-.004,0)+.0012*np.sin(U*34)*np.sin(V*9); z=(V-.5)*.34*(1+.03*np.sin(U*7)); return np.stack([x,y,z+.006*np.sin(U*21)*o*5],-1)
        SM2=Part(98); SM2.trace=False; stripe=lambda U,V:np.where((np.abs(np.abs(V-.5)-.40)<.030)[...,None],np.array([.17,.25,.33]),np.array([.74,.70,.60])); sheet(SM2,run_,72,14,LINEN,cols=stripe); SM.put(SM2,ty,TT(0,0)-[0,0,0])
        top_=.0042; SM.put(kettle(),ry(.12-.75),TT(-.06,-.05)+[0,top_,0]); SM.put(mug(),ry(.9),TT(-.40,.10)+[0,top_,0]); SM.put(mug((.36,.46,.50),(.40,.24,.16),(.05,.030,.012),4),ry(3.6),TT(.34,-.20)); lay=rx(-np.pi/2)
        SM.put(book(.158,.225,.034,(.36,.075,.055),lying=True),ry(.55)@lay,TT(-.02,.36)); SM.put(book(.140,.205,.026,(.085,.16,.125),lying=True),ry(.95)@lay,TT(.005,.345)+[0,.034,0])
        SM.put(open_book(),ry(.12+.25),TT(.42,.17)+[0,0,0]); bw=TT(-.42,-.17)+[0,top_*0,0]; SM.put(bowl(),p=bw)
        for k,(x_,z_,y_,q_) in enumerate(((.055,.0,.020,.3),(-.030,.050,.020,1.4),(-.032,-.050,.020,4.),(.012,.004,.072,2.2),(-.066,.004,.034,5.))): SM.put(apple(((.50,.045,.035),(.42,.06,.03),(.46,.22,.05),(.52,.05,.04),(.33,.36,.07))[k],k+3),ry(q_)@rx(.25*np.sin(k*2.)),bw+[x_,y_,z_])
        SM.put(candle(.10),ry(2.),TT(.16,-.30)); 
        HW.Q=.6 # bed: log frame, mattress, a patchwork quilt that hangs over the side, two pillows
        B=Part(32); BL=(.95,.90,.83)
        for z in(-.62,.62): B.box((z,.30,0),(.045,.17,1.96),mat=PLANK,col=BL,b=.008,grain=2)
        for x in(-1,1):
            for z,h in((-1,1.02),(1,.64)): B.log((x*.66,0,z*1.0),(x*.66,h,z*1.0),.047,LOGW,BL,18,r1=.043,wob=.02); turned(B,[(.043,0),(.047,.008),(.044,.022),(.028,.038),(0,.044)],18,(x*.66,h,z*1.0),mat=LOGW,col=BL,k=3)
        for y,z in((.44,-1),(.66,-1),(.90,-1),(.36,1),(.56,1)): B.log((-.66,y,z*1.0),(.66,y,z*1.0),.031,LOGW,BL,14,wob=.02)
        for x in np.linspace(-.5,.5,6): B.log((x,.66,-1.0),(x,.90,-1.0),.014,LOGW,BL,10,rings=2,wob=0)
        soft(B,(1.24,.20,1.90),(0,.42,.0),mat=LINEN,col=(.80,.77,.69),e=.22,n=10,m=6,seed=2)
        pal=np.array([(.30,.065,.055),(.62,.57,.46),(.10,.17,.23),(.50,.33,.11),(.15,.21,.13),(.46,.42,.36)])
        def quilt(U,V):
            hw=.625; ov=.30; s_=(U-.5)*2*(hw+ov); o=np.maximum(np.abs(s_)-hw,0); z=-.50+1.46*V; puff=np.abs(np.sin(U*np.pi*9))**.45*np.abs(np.sin(V*np.pi*8))**.45; fold=.030*np.sin(z*11+np.sign(s_)*1.2)*np.clip(o/.2,0,1)+.012*np.sin(z*25+s_*3)*np.clip(o/.2,0,1); x=np.sign(s_)*(np.minimum(np.abs(s_),hw)+.030*np.sin(np.clip(o/.05,0,1)*np.pi/2)+fold); y=.538-np.maximum(o-.02,0)*.96+.012*puff*(o<=0)+.007*np.sin(s_*9+z*5)*(o<=0); return np.stack([x+np.sign(s_)*.010*puff*(o>0),y,z],-1)
        qc=lambda U,V:pal[(np.minimum((U*9).astype(int),8)*2+np.minimum((V*8).astype(int),7)*3+np.minimum((U*9).astype(int),8)*np.minimum((V*8).astype(int),7))%6]*(1-.25*(np.abs(np.sin(U*np.pi*9))*np.abs(np.sin(V*np.pi*8))<.12))[...,None]
        tr_=B.trace; B.trace=False; sheet(B,quilt,90,64,LINEN,cols=qc); B.trace=tr_; B.proxy(BOXV*np.array([.66,.10,.74])+[0,.44,.23],BOXF,LINEN,(.35,.25,.18))
        for k,x in enumerate((-.31,.31)): soft(B,(.56,.15,.36),(x,.575,-.735),ry(.05*(1-2*k))@rx(.24),LINEN,(.84,.81,.74),e=.62,n=12,m=8,wr=.010,seed=7+k)
        sheet(B,lambda U,V:np.stack([(U-.5)*1.27,.556+.012*np.sin(V*np.pi)+.004*np.sin(U*30),-.52+.20*V],-1),30,6,LINEN,(.84,.81,.74)); M.put(B,ry(np.pi),(-2.65,FL,-1.42))
        # shelf: five boards, books that lean on each other, a jar or two
        S=Part(33); q=np.random.default_rng(6); 
        for x in(-.56,.56): S.box((x,.92,0),(.026,1.84,.28),mat=BOARD,col=(.96,.90,.84),b=.003,grain=1)
        for y in(.06,.47,.88,1.29,1.826): S.box((0,y,0),(1.096,.024,.275),mat=BOARD,col=(.96,.90,.84),b=.003,grain=0)
        S.box((0,.92,-.134),(1.10,1.80,.010),mat=PLANK,col=(.62,.55,.48),b=.001,grain=1); S.box((0,.024,.110),(1.09,.046,.018),mat=BOARD,col=(.90,.84,.78),b=.002,grain=0); M.put(S,ry(np.pi/2),(-3.20,FL,1.75)); S=Part(34); S.trace=False
        pal=[(.30,.065,.05),(.075,.14,.21),(.10,.17,.095),(.42,.28,.10),(.50,.44,.34),(.15,.08,.12),(.48,.20,.08),(.09,.09,.10),(.33,.30,.26)]
        for y in(.0725,.4825,.8925,1.3025):
            x=-.535; lim=.53
            while x<lim-.05:
                u=q.random()
                if u<.07 and x<.2: # a small pile lying down
                    for k in range(int(q.integers(2,4))): t=q.uniform(.020,.036); S.put(book(q.uniform(.13,.15),q.uniform(.20,.225),t,pal[q.integers(9)],lying=True),ry(q.normal(0,.08)+np.pi/2)@lay,(x+.215,y+.0+(0 if k==0 else yy),.075)); yy=t if k==0 else yy+t
                    x+=.24; continue
                if u<.12: S.put(jar(.040,.10,((.55,.42,.27),(.25,.34,.33),(.62,.58,.48))[q.integers(3)]),p=(x+.05,y,.02)); x+=.105; continue
                if u<.17: x+=q.uniform(.05,.12); continue
                w=q.uniform(.018,.044); h=q.uniform(.195,.30); d=q.uniform(.14,.185); ln=q.normal(0,.012)+(.10 if u>.95 else 0); S.put(book(d,h,w,np.array(pal[q.integers(9)])*q.uniform(.8,1.2)),rz(0)@ry(np.pi/2)@rx(ln),(x+w/2+max(ln,0)*h*0,y+abs(ln)*w/2,.112+q.normal(0,.004))); x+=w+.0012+max(ln,0)*h
        SM.put(S,ry(np.pi/2),(-3.20,FL,1.75))
        for y_,x_,o_ in((1.838,-.30,jar(.06,.15,(.34,.20,.13))),(1.838,.28,pot(.075,.11))): SM.put(o_,p=(-3.20,FL+y_,1.75-x_))
        HW.Q=.6 # braided rug
        a_=np.linspace(0,2*np.pi,57)
        for k in range(17): q_=.055+.058*k; cl=((.30,.075,.055),(.60,.53,.40),(.10,.16,.21),(.60,.53,.40))[(k//2)%4]; wire(M,[(.70+q_*1.28*np.cos(t),FL+.0085,.50+q_*.98*np.sin(t)) for t in a_],.0195,ROPE,cl,6,1,2.1,False,tile=.07)
        chair(M,(1.72,FL,.62),1.78,True,(.78,.70,.62),(.26,.085,.07)); lantern(M,(1.2,top-.63,-1.2),1.15,.34); lantern(M,(-1.9,top-.63,.4),1.15,.34)
        HW.Q=.9 # curtains drawn back beside each window
        for (x0,x1,zz,sg) in [(w[0],w[1],D2-.165,-1) for w in wf]+[(w[0],w[1],-D2+.165,1) for w in wb]:
            wire(SM,[(x0-.16,FL+2.03,zz),(x1+.16,FL+2.03,zz)],.0075,IRON,(.12,.11,.10),10,2)
            for e_,x in((1,x0-.13),(-1,x1+.13)):
                f=lambda U,V,x=x,e_=e_:np.stack([x+e_*(U*(.17+.11*np.abs(V-.42)**1.3)+.0),FL+2.035-1.17*V,zz+.020*np.sin(U*np.pi*7+.4*np.sin(V*5))*(.35+.65*V**.5)],-1); sheet(SM,f,44,12,LINEN,(.70,.64,.52))
                wire(SM,[(x+e_*.0,FL+2.035-.50,zz-.024),(x+e_*.09,FL+2.035-.515,zz-.030),(x+e_*.185,FL+2.035-.50,zz-.024),(x+e_*.185,FL+2.035-.50,zz+.024),(x+e_*.09,FL+2.035-.515,zz+.030),(x,FL+2.035-.50,zz+.024),(x,FL+2.035-.50,zz-.024)],.006,ROPE,(.80,.62,.40),6,3)
    HW.Q=.42 if lod==0 else .2
    if lod==0: IN=M; M=OUT; M.px+=IN.px+HB.px; CH.px and M.px.extend(CH.px); CH.px=[]
    lantern(M,(-1.02,py-.50,pz-.24),1.15,.20); lantern(M,(1.95,py-.50,D2+1.2),1.15,.24)
    chair(M,(2.35,FL,D2+1.05),.25,True); chair(M,(-2.55,FL,D2+1.10),-.2,True)
    Q=Part(35); Q.lathe([(0,0),(.20,0),(.23,.02),(.23,.40),(.20,.43),(0,.43)],14,mat=WOOD,col=(.75,.58,.44),px=True,sharp=(1,4)); M.put(Q,p=(1.62,FL,D2+.75)); potted(M,(1.62,FL+.43,D2+.75),.62,3)
    potted(M,(-1.35,FL,pz-.42),.95,4); potted(M,(.85,FL,pz-.42),.85,7); potted(M,(-1.0,.0,pz+.55),1.15,9); potted(M,(.92,0,pz+.50),1.05,12)
    # firewood under the left eave
    WP=Part(14); WP.trace=False
    y=.02
    for k in range(8):
        z=-1.55+(k%2)*.07
        while z<1.45: rr=r.uniform(.055,.085); (firewood(WP,(-W2-.63+r.uniform(-.02,.02),y+.07,z),.44+r.uniform(-.03,.03),rr*1.06,np.pi/2+r.normal(0,.03),r,split=r.random()<.72,bark=BARK_OAK if r.random()<.6 else BARK_BIRCH) if lod==0 else M.log((-W2-.86,y+.07,z),(-W2-.40,y+.07,z),rr,BARK_OAK,(1,1,1),6,wob=.03,rings=2,px=False)); z+=rr*2+.012
        y+=.135
    M.proxy(BOXV*np.array([.24,.55,1.55])+[-W2-.63,.55,-.05],BOXF,BARK_OAK,(1.4,1.2,1.0))
    for z in(-1.72,1.60): M.log((-W2-.63,-.1,z),(-W2-.63,1.35,z),.04,WOOD,(.8,.65,.5),7)
    # rain barrel: staves you can count, iron hoops, dark water
    Z=Part(36); pr=spline([(.262,0),(.292,.10),(.318,.24),(.332,.42),(.318,.60),(.292,.74),(.262,.84)],3 if not lod else 1); ns=18
    for k in range(ns):
        a0,a1=2*np.pi*k/ns+.012,2*np.pi*(k+1)/ns-.012; am=(a0+a1)/2; V=[];N=[];U=[];F=[]; cc=np.array((.95,.90,.84))*(1+Z.rng.normal(0,.09)); o_=Z.rng.random()*5
        for q,y in pr:
            for a,rr in((a0,.985),(a0+.03,1.),(a1-.03,1.),(a1,.985)): V.append((q*rr*np.cos(a),y,q*rr*np.sin(a))); N.append((np.cos(a+(a-am)*.8),0,np.sin(a+(a-am)*.8))); U.append((o_+(a-a0)*q/.9,y/.9+o_))
        for i in range(len(pr)-1):
            for m_ in range(3): p_=i*4+m_; F+=[(p_,p_+4,p_+1),(p_+1,p_+4,p_+5)]
        Z.add(V,N,U,F,WOOD,cc)
    Z.lathe([(.262,.84),(.236,.84)],24,mat=WOOD,col=(.9,.86,.8)); Z.lathe([(.236,.84),(.246,.74)],24,mat=WOOD,col=(.55,.5,.45)); Z.lathe([(.25,.755),(0,.755)],24,mat=PLAIN,col=(.018,.022,.020)); Z.lathe([(.25,.005),(.0,.005)],16,mat=WOOD,col=(.5,.5,.5))
    for y in(.09,.25,.59,.75): q=float(np.interp(y,pr[:,1],pr[:,0])); g_=(np.interp(y+.02,pr[:,1],pr[:,0])-np.interp(y-.02,pr[:,1],pr[:,0]))/.04; Z.lathe([(q-.019*g_+.001,y-.019),(q-.018*g_+.0045,y-.018),(q+.018*g_+.0045,y+.018),(q+.019*g_+.001,y+.019)],28 if not lod else 12,mat=IRON,col=(.17,.15,.14))
    Z.proxy(BOXV*np.array([.27,.42,.27])+[0,.42,0],BOXF,WOOD,(.9,.86,.8))
    M.put(Z,p=(W2+.45,-.02,D2+.05))
    CH.merge(WP) if lod==0 else None
    return (M,CH,IN,HB,SM) if lod==0 else (M,CH)
def cabin1():
    global LOD
    LOD=1; import build; build.LOG_N=6
    try: return cabin(1)
    finally: LOD=0; build.LOG_N=0
COL=dict(floors=[dict(c=[0,0],h=[W2,D2],y=FL),dict(c=[0,D2+1.25],h=[W2+.2,1.12],y=FL),dict(c=[-.08,D2+2.35+.45],h=[.78,.50],ramp=[FL,-.02])],
 walls=[dict(c=[-2.08,D2],h=[1.62,.17]),dict(c=[2.08,D2],h=[1.62,.17]),dict(c=[0,-D2],h=[W2+.3,.17]),dict(c=[-W2,0],h=[.17,D2+.3]),dict(c=[W2+.2,0],h=[.45,D2+.3]),
  dict(c=[1.25,-1.35],h=[.80,.55]),dict(c=[-2.65,-1.42],h=[.74,1.08]),dict(c=[-3.18,1.75],h=[.2,.6]),dict(c=[1.75,.55],h=[.42,.45]),dict(c=[2.35,D2+1.05],h=[.38,.48]),dict(c=[-2.55,D2+1.10],h=[.38,.48]),dict(c=[1.62,D2+.75],h=[.25,.25]),
  dict(c=[-2.33,D2+2.23],h=[1.32,.07]),dict(c=[2.25,D2+2.23],h=[1.40,.07]),dict(c=[-W2-.08,D2+1.25],h=[.07,1.1]),dict(c=[W2+.08,D2+1.25],h=[.07,1.1]),dict(c=[-W2-.63,-.05],h=[.30,1.7]),dict(c=[W2+.45,D2+.05],h=[.36,.36]),dict(c=[-.62-.3,1.9],h=[.35,.06])])
