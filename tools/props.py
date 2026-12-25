"""Everything else that stands in the valley: bridge, jetty, boat, pavilion, swing, camp, rocks, falls, flowers, ducks."""
import numpy as np, pickle, json, sys
from scipy.ndimage import map_coordinates
from build import *; from cabin import *; import cabin as CB
from layout import *; from noise import fbm, ss
from trees import unit
D=dict(np.load('build/terrain.npz')); Hm=D['h'].copy()
def S(k,x,z,o=1): return map_coordinates(D[k] if isinstance(k,str) else k,[(np.asarray(z,float)+320)/640*1024-.5,(np.asarray(x,float)+320)/640*1024-.5],order=o,mode='nearest')
import os
_h2=np.load('build/bed.npz')['h'] if os.path.exists('build/bed.npz') else None; _w=np.load('build/water_raw.npz') if os.path.exists('build/water_raw.npz') else None; _eta=np.where(_w['h']>.02,_w['h']+_w['b'],-99.) if _w is not None else None
def Y(x,z): return float(map_coordinates(_h2,[[(z+320)/.3125-.5],[(x+320)/.3125-.5]],order=1,mode='nearest')[0]) if _h2 is not None else float(S(Hm,[x],[z])[0])
def WL(x,z,r=2,dflt=None):
    """level of the running water next to a point, from the last settled run"""
    if _eta is None: return dflt
    j,i=int((z+265.)/.15625),int((x+12.5)/.15625)
    if not(r<=j<_eta.shape[0]-r and r<=i<_eta.shape[1]-r): return dflt
    q=_eta[j-r:j+r+1,i-r:i+r+1]; q=q[q>-90]; return float(np.median(q)) if len(q) else dflt
OAKW=(.92,.83,.72)
def bridge(L=8.6,w=1.75,rise=.72):
    M=Part(41); M.dm=(PLANK,LOGW); f=lambda x:rise*(1-(2*x/L)**2); n=int(L/.165)
    for k in range(n): x=-L/2+(k+.5)*L/n; a=np.arctan(-rise*8*x/L**2); M.box((x,f(x)+.02,0),(L/n-.012,.052,w+M.rng.uniform(-.03,.04)),R=rz(a),col=(.90,.76,.62),b=.008,grain=2,tile=1.1,var=.11)
    m=10
    for sg in(-1,1):
        P=[(x,f(x)-.155,sg*(w/2-.13)) for x in np.linspace(-L/2-.35,L/2+.35,m+1)]
        for i in range(m): M.beam(P[i],P[i+1],.14,.26,col=(.80,.64,.50),ext=.012)
        px=np.linspace(-L/2+.10,L/2-.10,6)
        for x in px: M.box((x,f(x)+.42,sg*(w/2+.005)),(.095,1.16,.095),col=OAKW,b=.012); M.box((x,f(x)+1.025,sg*(w/2+.005)),(.125,.04,.125),col=OAKW,b=.012)
        Q=[(x,f(x)+.93,sg*(w/2+.005)) for x in np.linspace(px[0]-.12,px[-1]+.12,13)]
        for i in range(12): M.beam(Q[i],Q[i+1],.115,.05,col=(1.0,.84,.68),ext=.006)
        for i in range(5):
            a,b=px[i],px[i+1]; M.beam((a,f(a)+.30,sg*(w/2+.005)),(b,f(b)+.30,sg*(w/2+.005)),.045,.08,col=OAKW)
            M.beam((a+.04,f(a)+.34,sg*(w/2+.005)),(b-.04,f(b)+.88,sg*(w/2+.005)),.035,.06,col=OAKW); M.beam((a+.04,f(a)+.88,sg*(w/2+.005)),(b-.04,f(b)+.34,sg*(w/2+.005)),.032,.06,col=OAKW)
    for sg in(-1,1):
        r=M.rng
        for y in range(3):
            for z in np.arange(-1.05,1.0,.42): M.box((sg*(L/2+.10+.04*y+r.uniform(-.03,.03)),-.35-.30*y,z+.21+(y%2)*.12-.06),(.52,.29,.41),mat=MASONRY,b=.04,tile=1.0,var=.14,grain=2)
    lantern(M,(-L/2+.10,f(px[0])+1.04,w/2+.005),.95,0); lantern(M,(L/2-.10,f(px[0])+1.04,-w/2-.005),.95,0); return M
def jetty(L=22.):
    M=Part(42); M.dm=(PLANK,LOGW); w=1.7; n=int(L/.158); y=.62; r=M.rng
    for k in range(n): z=(k+.5)*L/n; M.box((r.uniform(-.015,.015),y,z),(w+r.uniform(-.03,.05),.045,L/n-.012),R=ry(r.normal(0,.006)),col=(.86,.80,.72),b=.007,grain=0,tile=1.1,var=.13)
    E=3.6;EW=5.2; m=int(E/.158)
    for k in range(m): z=L+(k+.5)*E/m; M.box((0,y,z),(EW+r.uniform(-.04,.05),.045,E/m-.012),col=(.86,.80,.72),b=.007,grain=0,tile=1.1,var=.13)
    for sg in(-1,1):
        M.beam((sg*.62,y-.13,-.3),(sg*.62,y-.13,L+E),.07,.20,col=(.62,.52,.44)); M.beam((sg*2.3,y-.13,L+.05),(sg*2.3,y-.13,L+E-.05),.07,.20,col=(.62,.52,.44))
    for z in np.arange(.8,L,2.65):
        for sg in(-1,1): t=y+.34 if int(z/2.65)%2==0 else y+.03; M.log((sg*(w/2+.075),-3.2,z),(sg*(w/2+.075)+r.uniform(-.02,.02),t,z),.082,None,(.80,.76,.70),9,tile=.8)
        M.beam((-w/2-.12,y-.27,z),(w/2+.12,y-.27,z),.06,.14,col=(.60,.50,.42))
    for x,z in((-EW/2-.06,L+.1),(EW/2+.06,L+.1),(-EW/2-.06,L+E-.1),(EW/2+.06,L+E-.1),(-EW/2-.06,L+E/2),(EW/2+.06,L+E/2)): M.log((x,-4.4,z),(x,y+.55,z),.10,None,(.80,.76,.70),10,tile=.8)
    for x in(-EW/2-.06,EW/2+.06): # rope between end posts
        for a,b in((L+.1,L+E/2),(L+E/2,L+E-.1)): t=np.linspace(0,1,9); M.path([(x,y+.44-.16*np.sin(np.pi*q),a+(b-a)*q) for q in t],.015,ROPE,(.80,.72,.58),8,tile=.07)
    for k,(x,yaw) in enumerate(((-1.15,.18),(1.15,-.16))):  # two deck chairs facing the water
        C=Part(50+k); C.dm=(PAINT,LOGW) if k else (BOARD,LOGW); C.tone=(.95,1.,1.05); c=(.93,.90,.84) if k==0 else (.42,.58,.60)
        for s in range(6): C.beam((-.26+.104*s,.36,.34),(-.30+.12*s,.27,-.16),.088,.020,col=c); C.beam((-.27+.108*s,.27,-.17),(-.34+.136*s,1.02-.04*abs(s-2.5),-.62),.098,.018,up=(0,.5,1),col=c)
        for sg in(-1,1): C.beam((sg*.37,.02,.40),(sg*.37,.55,.32),.035,.09,up=(0,0,1),col=c); C.beam((sg*.37,.03,-.72),(sg*.37,.37,.40),.035,.10,col=c); C.beam((sg*.40,.565,.44),(sg*.40,.545,-.42),.13,.022,col=c); C.beam((sg*.37,.05,-.40),(sg*.37,.55,-.36),.035,.08,up=(0,0,1),col=c)
        M.put(C,ry(yaw),(x,y+.022,L+E-1.75))
    M.trace=False; T=Part(53); T.lathe([(0,.40),(.24,.40),(.245,.415),(.24,.43),(0,.43)],18,col=(.62,.50,.36),mat=BOARD,sharp=(1,3)); [T.beam((.15*np.cos(a),0,.15*np.sin(a)),(.08*np.cos(a),.41,.08*np.sin(a)),.03,.03) for a in(0,2.1,4.2)]; import homeware as HM; T.put(HM.mug((.80,.78,.70),seed=5),ry(.7),(.09,.432,.03)); T.put(HM.book(.15,.21,.022,(.16,.26,.30),np.random.default_rng(3)),ry(.4),(-.07,.432,-.02)) if False else None; M.put(T,None,(0,y+.022,L+E-1.55)); M.trace=True
    M.log((-w/2-.075,.3,1.0),(-w/2-.075,y+2.15,1.0),.06,None,(.82,.77,.70),8); M.beam((-w/2-.075,y+2.05,1.0),(-w/2+.42,y+2.05,1.0),.045,.05,col=(.66,.56,.47)); lantern(M,(-w/2+.36,y+1.50,1.0),1.15,.22)
    M.log((EW/2+.06,y+.4,L+E-.1),(EW/2+.06,y+2.05,L+E-.1),.055,None,(.82,.77,.70),8); M.beam((EW/2+.06,y+1.95,L+E-.1),(EW/2-.44,y+1.95,L+E-.1),.045,.05,col=(.66,.56,.47)); lantern(M,(EW/2-.38,y+1.40,L+E-.1),1.15,.22); return M
def boat():
    M=Part(43); L=3.9; n=17; Z=np.linspace(-1,1,n); st=6
    hw=lambda z:.66*np.where(z<0,(1-np.abs(z)**3.2*.42),(1-np.abs(z)**2.1))+.012; sheer=lambda z:.46+.13*z**2+.05*np.maximum(z,0); keel=lambda z:.02+.20*np.maximum(z-.55,0)**1.5*2.2
    def sec(z,u): # u 0 keel .. 1 sheer
        w=float(hw(z));h0=float(keel(z));h1=float(sheer(z)); a=u**.72; return np.array([w*np.sin(min(1,a*1.02)*np.pi/2)**.85,h0+(h1-h0)*u**1.35,z*L/2])
    pal=[(.92,.90,.84),(.90,.88,.82),(.88,.86,.80),(.90,.88,.82),(.20,.36,.42),(.92,.90,.84)]
    for sg in(-1,1):
        for k in range(st):
            u0,u1=k/st,(k+1.12)/st; u1=min(u1,1); V=[];N=[];U=[];F=[]
            for i,z in enumerate(Z):
                a,b=sec(z,u0),sec(z,u1); o=unit(np.array([a[1]-b[1]+1e-4,b[0]-a[0]-.4*(k==0),0])*[-1,-1,0]); o=np.array([abs(b[1]-a[1]),-(b[0]-a[0]),0]);o=o/np.linalg.norm(o); t=.012; a2=a+o*t; 
                for q,nn in((a2,o),(b,o),(b-o*.010,-o),(a2-o*.022,-o)): V.append(q*[sg,1,1]);N.append(nn*[sg,1,1]);U.append((z*2.2,(q[1])*1.1))
            for i in range(n-1):
                p=i*4;q=p+4; F+=[(p,p+1,q),(p+1,q+1,q),(p+2,p+3,q+2),(p+3,q+3,q+2),(p,q,p+3),(q,q+3,p+3)]
            M.add(V,N,np.array(U)[:,::-1],F,PAINT,np.array(pal[k])*(.92 if k!=4 else .62))
            M.proxy(np.array([[*(sec(z,uu)*[sg,1,1])] for z in Z[::2] for uu in(u0,u1)]),[(2*i,2*i+1,2*i+2) for i in range(8)]+[(2*i+1,2*i+3,2*i+2) for i in range(8)],WOOD,pal[k])
        P=[sec(z,1)*[sg,1,1]+[0,.012,0] for z in Z]
        for i in range(n-1): M.beam(P[i],P[i+1],.055,.028,mat=BOARD,col=(.95,.90,.84),ext=.006,px=False)
        for z in(-.72,-.45,-.18,.10,.36,.60):
            q=[sec(z,u)*[sg,1,1]*[.975,1,1]+[0,.018,0] for u in np.linspace(.02,.98,6)]
            for i in range(5): M.beam(q[i],q[i+1],.03,.022,up=(0,0,1),mat=LOGW,col=(.95,.88,.80),px=False)
        M.path([sec(.05,1)*[sg,1,1]+[0,.02,0],sec(.05,1)*[sg,1,1]+[0,.09,0]],.012,IRON,(.30,.22,.10),8)
    M.box((0,sheer(-1)-.21,-L/2+.005),(1.02,.46,.035),mat=BOARD,col=(.95,.90,.84),b=.01)
    for z,h in((-.66,.30),(-.02,.30),(.52,.33)): M.box((0,h,z*L/2),(2*float(hw(z))*.90,.028,.24),mat=BOARD,col=(1.05,1.0,.95),b=.007,grain=0)
    for x in(-.24,-.08,.08,.24): M.box((x,.055,-.1),(.13,.016,2.5),mat=PLANK,col=(.92,.86,.78),b=.004,px=False)
    M.path([(0,.56,1.92),(.05,.50,2.02),(.02,.36,2.05),(-.02,.45,1.96),(0,.52,1.9)],.012,ROPE,(.84,.74,.58),8,tile=.07); M.lathe([(0,0),(.13,0),(.145,.02),(.15,.20),(.14,.20),(.135,.03),(0,.03)],14,(.28,.075,-.75),mat=IRON,col=(.42,.44,.44)); return M
def oar():
    """points along +z, handle behind the pivot, blade far out"""
    M=Part(47); W=(1.0,.94,.86); M.log((0,0,-.56),(0,0,1.80),.0205,LOGW,W,14,wob=0,tile=1,px=False,r1=.018); M.log((0,0,-.68),(0,0,-.54),.019,LOGW,(.80,.70,.60),14,wob=0,tile=1,px=False); M.log((0,0,-.09),(0,0,.09),.027,LEATHER,(.30,.20,.12),14,wob=0,px=False)
    V=[];N=[];U=[];F=[]; Z=np.linspace(0,1,9)
    for z in Z:
        w=.070*(.42+.58*np.sin(min(1,z*1.6)*np.pi/2))*(1-.35*max(0,z-.88)/.12); zz=1.72+z*.56; cv=.018*np.sin(z*np.pi)
        for x,t in((-1,0),(0,1),(1,0)): V.append((x*w,.004+.012*t*(1-z*.6)-cv,zz)); N.append((x*.25,1,0)); U.append((zz,x*w))
        for x,t in((-1,0),(0,1),(1,0)): V.append((x*w,-.004-.012*t*(1-z*.6)-cv,zz)); N.append((x*.25,-1,0)); U.append((zz,x*w))
    for i in range(8):
        a=i*6; b=a+6
        for k in(0,1): F+=[(a+k,b+k,a+k+1),(a+k+1,b+k,b+k+1),(a+3+k,a+4+k,b+3+k),(a+4+k,b+4+k,b+3+k)]
    N=np.array(N,float); N/=np.linalg.norm(N,axis=1)[:,None]; M.add(V,N,np.array(U),F,LOGW,np.array((1.0,.94,.86))); return M
def fish():
    """a brook trout"""
    import homeware as HM; from twigs import strip
    M=Part(48); r=M.rng; Z=np.linspace(0,1,26); m=22; ry_=.056*np.clip(np.sin(np.pi*np.clip(Z*.93+.035,0,1)**.74),0,1)**.80*(1-.30*Z)+.004; rx_=ry_*(.60-.12*Z); ry_[-3:]=[.0165,.0150,.0150]; V=[];C=[];F=[];U=[]; sp=[(r.uniform(.08,.95),r.uniform(-.25,1.),r.choice([-1,1]),r.uniform(.0035,.0065),r.random()<.25) for _ in range(90)]
    for i,z in enumerate(Z):
        for k in range(m+1):
            a=k/m*2*np.pi; s,c=np.cos(a),np.sin(a); p=(c*rx_[i],s*ry_[i],(.5-z)*.42); t=s*.5+.5; base=np.array((.60,.60,.54))*(1-ss_(.32,.72,t))+np.array((.115,.125,.060))*ss_(.32,.72,t); pk=np.exp(-((s-.05)/.22)**2)*.55; base=base*(1-pk)+np.array((.46,.24,.19))*pk
            for (q,h,sd,rr,red) in sp:
                if False and np.sign(c)==sd and abs(q-z)*.42<rr*1.6 and abs(s-h)*ry_[i]<rr*1.6: base=np.array((.42,.06,.03)) if red else base*.18
            V.append(p);C.append(base);U.append((a*.05/.17,z*.42/.17))
    for i in range(len(Z)-1):
        for k in range(m): a=i*(m+1)+k; F+=[(a,a+1,a+m+1),(a+1,a+m+2,a+m+1)]
    V=np.array(V); N=blob(None,np.array(F),V); N[::m+1]=N[m::m+1]=unit(N[::m+1]+N[m::m+1]); N*=np.sign((V*[1,1,0]*N).sum(1,keepdims=True)+1e-9); M.add(V,N,U,F,GLAZE,np.array(C)*1.15)
    for sg in(-1,1): HM.turned(M,[(0,-.0045),(.0050,-.003),(.0062,0),(.0050,.003),(0,.0045)],12,(sg*.0185,.012,.176),rz(np.pi/2),GLAZE,(.015,.013,.010),k=2); HM.turned(M,[(.0060,-.0005),(.0084,0),(.0060,.0005)],14,(sg*.0195,.012,.176),rz(np.pi/2),PLAIN,(.55,.42,.14),k=1)
    def fin(p,d,side,L,W,c,n=5):
        y=unit(np.asarray(d,float)); x=np.asarray(side,float); x=unit(x-y*(x@y)); z=np.cross(x,y)
        for k in range(n): a=(k/(n-1)-.5)*1.0; dd=y*np.cos(a)+x*np.sin(a); xx=x*np.cos(a)-y*np.sin(a); Q,Nn,T,Fc=strip(L*(1-.18*abs(a)),W/n*2.1,2,2,.05,.1,0); R=np.stack([xx,dd,z],1); M.add(Q@R.T+np.asarray(p),Nn@R.T,T,Fc,BLADE,c)
    f1=(.26,.22,.11); f2=(.46,.20,.09)
    fin((0,.004,-.198),(0,.62,-.78),(0,.78,.62),.080,.075,f1,4); fin((0,-.004,-.198),(0,-.62,-.78),(0,-.78,.62),.080,.075,f1,4); fin((0,.050,.010),(0,.78,-.62),(0,.6,.8),.052,.075,f1,5); fin((0,-.040,-.095),(0,-.80,-.6),(0,-.6,.8),.040,.050,f2,4)
    for sg in(-1,1): fin((sg*.026,-.030,.115),(sg*.62,-.45,-.64),(0,-.8,.55),.052,.046,f2,4); fin((sg*.016,-.046,-.010),(sg*.5,-.6,-.62),(0,-.7,.7),.038,.034,f2,3)
    return M
ss_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def pavilion():
    M=Part(44); M.dm=(PLANK,LOGW); R=2.9; r=M.rng; n=6; A=lambda k:k*2*np.pi/n+np.pi/6; C=lambda k,q:np.array([np.cos(A(k))*q,0,np.sin(A(k))*q])
    for lv,(q,y0,h) in enumerate(((R+.75,-.55,.55),(R+.35,0,.17))):
        for k in range(n):
            a,b=C(k,q),C(k+1,q); m=5; d=(b-a)/m; yaw=np.arctan2(-(b-a)[2],(b-a)[0])
            for i in range(m): c=(a+d*(i+.5))*(1-.16/np.linalg.norm(a+d*(i+.5))); M.box((c[0],y0+h/2,c[2]),(np.linalg.norm(d)-.015,h,.42),R=ry(yaw),mat=MASONRY,b=.03,tile=1.1,var=.12,grain=0)
    fl=.17; M.trace=False
    for k in range(n): # slab floor
        a,b=C(k,R+.18),C(k+1,R+.18); m=4
        for i in range(m):
            t0,t1=i/m,(i+1)/m; q=[a*t0,b*t0,b*t1,a*t1]; q=[p*.0+p+unit(np.r_[(a+b)/2])*0+[0,fl-.012+r.uniform(-.004,.004),0] for p in q]; e=.985; ctr=np.mean(q,0); q=[ctr+(p-ctr)*e for p in q]; M.quad(q,(0,1,0),MASONRY,np.array([1.05,1.02,.96])*r.uniform(.86,1.10),uv=[(p[0]*.55+i*.3,p[2]*.55) for p in q])
    M.trace=True; M.proxy([C(k,R+.2)+[0,fl-.012,0] for k in range(6)]+[(0,fl-.012,0)],[(6,(k+1)%6,k) for k in range(6)],MASONRY,(1.05,1.02,.96))
    top=2.62
    for k in range(n):
        p=C(k,R-.12); M.box((p[0],fl+top/2,p[2]),(.17,top,.17),R=ry(-A(k)),col=OAKW,b=.018); M.box((p[0],fl+.07,p[2]),(.27,.14,.27),R=ry(-A(k)),mat=MASONRY,b=.02)
        q=C(k+1,R-.12); d=unit(q-p); M.beam(p+[0,fl+top-.06,0],q+[0,fl+top-.06,0],.13,.19,col=OAKW,ext=.10)
        for a,b in((p,d),(q,-d)):
            pts=[a+b*(.10+.52*np.sin(t))+[0,fl+top-.15-.55*np.cos(t)+.0,0] for t in np.linspace(.0,np.pi/2,5)]
            for i in range(4): M.beam(pts[i],pts[i+1],.055,.085,col=OAKW,ext=.01)
        if k not in(0,3): # rail and bench, two openings
            for y,w,t in((.92,.11,.05),(.52,.05,.06),(.16,.05,.06)): M.beam(p+[0,fl+y,0],q+[0,fl+y,0],w,t,col=OAKW)
            for t in np.linspace(0,1,12)[1:-1]: c=p+(q-p)*t; M.box((c[0],fl+.53,c[2]),(.028,.74,.045),R=ry(np.arctan2(-d[2],d[0])),col=OAKW,b=.004)
            i0=unit(-(p+q)); 
            for s in range(4): o=i0*(.10+.105*s); M.beam(p+d*.16+o+[0,fl+.445,0],q-d*.16+o+[0,fl+.445,0],.092,.03,col=(1.05,.88,.70))
            for t in(.14,.5,.86): c=p+(q-p)*t+i0*.25; M.box((c[0],fl+.21,c[2]),(.06,.42,.38),R=ry(np.arctan2(-d[2],d[0])),col=OAKW,b=.01)
    ey=fl+top+.10; er=R+.62; ay=ey+1.72
    for k in range(n):
        a,b=C(k,er)+[0,ey-.12,0],C(k+1,er)+[0,ey-.12,0]; c,d=C(k,.10)+[0,ay,0],C(k+1,.10)+[0,ay,0]
        # two pitches give the roof a gentle flare
        m0,m1=a+(c-a)*.36-[0,.13,0],b+(d-b)*.36-[0,.13,0]; tri_shingles(M,a,b,m0,m1,6,60+k); tri_shingles(M,m0,m1,c,d,9,70+k)
        M.beam(a+[0,.02,0],m0+[0,.045,0],.12,.045,col=(.60,.50,.42),px=False); M.beam(m0+[0,.045,0],c+[0,.05,0],.12,.045,col=(.60,.50,.42),px=False); M.beam(a+[0,-.07,0],b+[0,-.07,0],.035,.12,col=OAKW,px=False)
        M.beam(C(k,R-.05)+[0,ey-.06,0],C(k,.05)+[0,ay-.30,0],.08,.12,col=OAKW,px=False)
        for t in(.33,.66): e=C(k,er-.1)*(1-t)+C(k+1,er-.1)*t; M.beam(e+[0,ey-.25,0],e*.35+[0,ey+.80,0],.055,.08,col=OAKW,px=False)
    M.lathe([(.16,0),(.17,.05),(.09,.12),(.05,.22),(.10,.32),(.12,.40),(.08,.50),(.02,.62),(.0,.74)],14,(0,ay-.02,0),mat=WOOD,col=(.70,.55,.42),px=True); lantern(M,(0,ay-1.05,0),1.5,.55)
    return M
def tri_shingles(M,a,b,c,d,rows,seed): shingles(M,a,b,c,d,rows,.23,(.56,.52,.48),seed,moss=.35)
def swing(H=4.3):
    """a thick oak plank on two hemp ropes; each rope is tied round the limb and knotted under the seat"""
    import homeware as HM
    M=Part(45); w=.62
    for sx in(-1,1):
        x=sx*(w/2-.05); P=np.array([(x*(1-.25*t),.50+(H-.50)*t,0) for t in np.linspace(0,1,12)]); tube(M,P,.0125,9,ROPE,(.84,.74,.58),.07,wind=np.zeros(12)); wire=HM.wire
        wire(M,[(x,.50,0),(x,.462,.004),(x+.020,.448,.012),(x+.014,.432,-.014),(x-.018,.440,-.010),(x-.012,.458,.016),(x+.010,.452,.018)],.0125,ROPE,(.84,.74,.58),8,4,tile=.07); wire(M,[(x,.44,0),(x+.004,.40,.004),(x+.012,.36,-.002)],[.0125,.012,.016],ROPE,(.84,.74,.58),8,3,tile=.07)
        a=np.linspace(0,2*np.pi,19)
        for k,dx in enumerate((-.016,.012)): M.path([(x*.75+dx,H+.11+.132*np.cos(q),.132*np.sin(q)) for q in a],.0125,ROPE,(.84,.74,.58),8,tile=.07)
        wire(M,[(x*.75-.02,H-.02,.02),(x*.75+.022,H-.045,.022),(x*.75+.018,H-.066,-.018),(x*.75-.020,H-.052,-.016),(x*.75-.012,H-.028,.022)],.0125,ROPE,(.84,.74,.58),8,4,tile=.07)
    HM.hewn(M,(0,.50,0),(w,.045,.24),mat=PLANK,col=(.78,.76,.74),rng=M.rng,rough=.003,rd=.014,sub=3); return M
def camp():
    """a fire ring with split wood burning in it, a kettle on a tripod, logs to sit on"""
    import homeware as HM
    M=Part(46); r=M.rng
    for k in range(13):
        a=k*2*np.pi/13+r.uniform(-.05,.05); s=np.array([.24,.17,.20])*r.uniform(.82,1.16,3); HM.hewn(M,(.56*np.cos(a),.050+r.uniform(-.02,.01),.56*np.sin(a)),s,ry(-a+r.normal(0,.2))@rz(r.normal(0,.12)),mat=MASONRY,col=np.array([.98,.95,.91])*r.uniform(.62,.98),rng=r,rough=.016,rd=.06,sub=3)
    M.lathe([(0,.055),(.12,.050),(.30,.030),(.50,.004)],20,mat=MORTAR,col=(.16,.15,.145)); 
    for k in range(7): a=k*2*np.pi/7+.3; q=Part(700+k); HM.firewood(q,(0,0,0),.50,r.uniform(.036,.050),0,r,split=k%3!=0,char=.6); M.put(q,ry(np.pi/2-a)@rx(.62+r.uniform(-.06,.06)),(.19*np.cos(a),.175,.19*np.sin(a)),1.,(.42,.38,.36))
    for k,(x,z,a) in enumerate(((.10,.02,.4),(-.08,.06,1.9))): HM.firewood(M,(x,.075,z),.42,.045,a,r,split=True,char=.8)
    M.trace=False
    for k in range(60): a=r.uniform(0,6.28);q=.24*r.random()**.6; s=r.uniform(.012,.028); HM.soft(M,(s*1.4,s,s*1.2),(q*np.cos(a),.060+.03*(1-q/.24)+r.uniform(0,.012),q*np.sin(a)),ry(r.uniform(0,3)),EMIT,np.array((1.,.27,.045))*r.uniform(.25,1.),e=.7,n=2,m=2)
    M.trace=True; M.proxy(BOXV*np.array([.16,.2,.16])+[0,.26,0],BOXF,EMIT,(1.,.45,.12),1.5)
    for k in range(3): # tripod, chain, kettle
        a=k*2*np.pi/3+.5; M.log((.92*np.cos(a),-.06,.92*np.sin(a)),(-.05*np.cos(a),1.72,-.05*np.sin(a)),.024,LOGW,(.52,.49,.46),9,r1=.019,tile=.8,rings=5,wob=.05)
    HM.wire(M,[(.05*np.cos(t),1.60+.006*np.sin(t*2),.05*np.sin(t)) for t in np.linspace(0,4*np.pi,26)],.008,ROPE,(.8,.7,.55),6,2,tile=.07)
    for k in range(15): y=1.56-k*.034; t=np.linspace(0,2*np.pi,9); M.path([((.009*np.cos(q) if k%2 else 0),y+.021*np.sin(q),(0 if k%2 else .009*np.cos(q))) for q in t],.0026,IRON,(.12,.115,.11),5)
    M.put(HM.kettle((.060,.058,.056)),ry(.9),(0,.80,0))
    for a,l in((-.95,1.55),(1.35,1.7),(3.1,1.35)):
        c=np.array([1.75*np.cos(a),0,1.75*np.sin(a)]); d=np.array([-np.sin(a),0,np.cos(a)])*l/2; M.log(c-d+[0,.20,0],c+d+[0,.20,0],.20,BARK_OAK,(1,1,1),22,wob=.03,rings=6,tile=.8)
    M.log((1.0,-.05,-1.35),(1.0,.42,-1.35),.20,BARK_OAK,(1,1,1),22,r1=.185,tile=.8); M.trace=False
    M.put(HM.mug((.20,.34,.40),seed=3),ry(2.1),(1.04,.42,-1.28)); M.put(HM.mug((.62,.30,.16),seed=4),ry(.3),(.93,.42,-1.42)); M.trace=True; return M
def bench():
    M=Part(47); M.dm=(PLANK,LOGW);
    for x in(-.62,.62): M.log((x,-.18,.0),(x,.36,.0),.13,BARK_OAK,(1,1,1),10,tile=.8); M.beam((x,.30,-.14),(x*1.02,.95,-.34),.08,.09,up=(0,0,1),col=OAKW)
    for k in range(3): M.box((0,.415,.14-.125*k),(1.75,.055,.115),col=(1.02,.84,.66),b=.012)
    for k in range(2): M.box((0,.66+.17*k,-.235-.055*k),(1.7,.135,.035),R=rx(-.28),col=(1.02,.84,.66),b=.01)
    return M
def fence():
    M=Part(48); M.dm=(PLANK,LOGW);
    for x in(-1.5,1.5): M.log((x,-.55,0),(x,1.08,0),.062,None,(.86,.83,.78),8,r1=.055,tile=.8)
    for y in(.42,.86): M.log((-1.72,y+M.rng.uniform(-.03,.03),.045),(1.72,y+M.rng.uniform(-.03,.03),.045),.043,None,(.88,.85,.80),7,rings=4,wob=.04,tile=.8)
    return M
def signpost(boards):
    """boards: list of (row in the sign sheet, yaw towards the place)"""
    M=Part(49); M.dm=(PLANK,LOGW); h=1.5+.27*len(boards); M.log((0,-.4,0),(0,h+.12,0),.065,None,(.86,.80,.72),9,r1=.058,tile=.8); M.lathe([(.075,0),(.08,.02),(.0,.11)],9,(0,h+.10,0),mat=LOGW,col=(.8,.74,.66))
    for i,(k,yaw) in enumerate(boards):
        y=h-.12-.27*i; R=ry(yaw); w,t,L=.205,.032,.98; z0=.0; pts=[(0,-w/2),(L-.13,-w/2),(L,0),(L-.13,w/2),(0,w/2)]; off=np.array([-.17,y,.085]); 
        f=[np.array([p[0],p[1],t/2]) for p in pts]; b=[np.array([p[0],p[1],-t/2]) for p in pts]; col=np.array([1.08,.88,.66]); T=lambda q:(np.array(q)+off)@R.T+[0,0,0]
        for side,ps in((1,f),(-1,b)): 
            uv=[((p[0]/L if side>0 else 1-p[0]/L),k+(p[1]/w*.94+.5)) for p in ps]; M.add(T(ps),np.tile(R@np.array([0,0,side]),(5,1)),uv,[(0,1,2),(0,2,4),(2,3,4)],WATERFALL,col)
        for j in range(5): j2=(j+1)%5; q=[f[j],f[j2],b[j2],b[j]]; e=f[j2]-f[j]; nn=np.cross(e,[0,0,1.]); M.quad(T(q),R@nn,WOOD,col*.8)
        M.proxy(T(f+b),[(0,1,2),(0,2,4),(2,3,4),(5,7,6),(5,9,7),(7,9,8)],WOOD,col)
    return M
def rock(seed,sub=3,flat=.75,cuts=9,rough=.10,base=.35):
    r=np.random.default_rng(seed); V,F=ico(sub); P=V.copy(); 
    for k in range(cuts): n=unit(r.normal(size=3)*[1,.8,1]); d=r.uniform(.62,.90); o=P@n-d; m=o>0; P[m]-=n*(o[m]*.90)[:,None]
    P*=np.array([r.uniform(.95,1.3),flat*r.uniform(.8,1.15),r.uniform(.75,1.0)]); n0=unit(P); 
    def f3(p,s,o): return fbm((p[:,0]*s+o+p[:,1]*.7*s)[None],(p[:,2]*s-o+p[:,1]*.6*s)[None],4,seed+5)[0]
    P=P+n0*(rough*f3(P,2.1,3.1)+rough*.35*f3(P,6.,9.7))[:,None]; low=P[:,1]<-base*.6; P[low,1]=-base*.6-(-base*.6-P[low,1])*.35; N=blob(None,F,P); an=np.abs(N); UV=np.where((an[:,1]>=np.maximum(an[:,0],an[:,2]))[:,None],P[:,[0,2]],np.where((an[:,0]>an[:,2])[:,None],P[:,[2,1]],P[:,[0,1]]))
    return P,N,UV,F
def rockpart(seed,**k):
    """triangles get their own box-mapped corners so the texture never smears"""
    M=Part(seed); P,N,UV,F=rock(seed,**k); g=np.abs(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])); ax=np.argmax(g,1); r=M.rng; c=np.array([1,.99,.96])*r.uniform(.88,1.06)
    for a,(u,v) in enumerate(((2,1),(0,2),(0,1))):
        f=F[ax==a]; 
        if len(f)==0: continue
        ix,inv=np.unique(f.ravel(),return_inverse=True); M.add(P[ix],N[ix],P[ix][:,[u,v]]*.62+a*.31,inv.reshape(-1,3),ROCK,c)
    P1,N1,_,F1=rock(seed,**{**k,'sub':1}); M.proxy(P1,F1,ROCK,c); return M
def fallen():
    M=Part(61); r=M.rng; t=np.linspace(0,1,9); P=np.c_[-2.4+4.8*t,.24+.05*np.sin(t*5),.18*np.sin(t*3.1)]; R=.27*(1-.35*t); tube(M,P,R,16,BARK_OAK,(.92,.92,.88),.8,cap=True,shape=lambda L,a:1+.07*np.sin(a*3+L[:,None]*2)+.04*np.sin(a*7-L[:,None]*3)); M.proxy(BOXV*np.array([2.4,.20,.20])+[0,.24,.1],BOXF,BARK_OAK,(1,1,1))
    for x,a in((-.9,.7),(.6,-.9),(1.5,.4)): M.log((x,.35,.1),(x+.25,.95,.1+a*.6),.05,BARK_OAK,(.9,.9,.86),6,r1=.025)
    for k in range(22): x=r.uniform(-2.1,1.9); s=r.uniform(.03,.075); a=r.uniform(.2,2.6); y=.24+.23*np.sin(a);z=.12+.23*np.cos(a); shroom(M,(x,y,z),s*.7,(.50,.33,.16),r,flat=True)
    return M
def stump():
    M=Part(62); P=np.array([[0,y,0] for y in(-.3,0,.12,.28,.46)]); tube(M,P,np.array([.40,.38,.31,.275,.265]),18,BARK_OAK,(1,1,1),.8,cap=True,shape=lambda L,a:1+(.22*np.exp(-np.maximum(L-.3,0)/.12))[:,None]*np.maximum(np.sin(a*5),-.2)+.03*np.sin(a*7)); M.proxy(BOXV*np.array([.24,.23,.24])+[0,.23,0],BOXF,BARK_OAK,(1,1,1)); r=M.rng
    for k in range(5): a=r.uniform(0,6.28); shroom(M,(.40*np.cos(a),.02,.40*np.sin(a)),r.uniform(.03,.055),(.55,.10,.05),r)
    return M
def shroom(M,p,s,col,r,flat=False):
    import homeware as HM
    q=M.trace; M.trace=False; p=np.asarray(p,float); R=rx(r.normal(0,.2))@rz(r.normal(0,.2)); n=22 if not flat else 11; op=r.uniform(.75,1.1)
    if not flat:
        HM.turned(M,[(0,0),(s*.40,s*.02),(s*.42,s*.18),(s*.30,s*.42),(s*.24,s*1.0),(s*.235,s*1.62)],14,p,R,PLAIN,(.72,.68,.56),k=2); HM.turned(M,[(s*.245,s*1.22),(s*.33,s*1.13),(s*.44,s*.98),(s*.43,s*.965),(s*.30,s*1.08),(s*.24,s*1.15)],18,p,R,PLAIN,(.78,.74,.62),k=2)
    h=0 if flat else s*1.55; H=lambda t:(s*1.10*np.sin(t*np.pi/2)**.92,h+s*(.10+.80*op*np.cos(t*np.pi/2)**.85)); T=np.linspace(0,1,8)[::-1]; prof=[(s*1.04,h+s*.015),(s*1.09,h+s*.05)]+[H(t) for t in T]; c0=np.array(col); HM.turned(M,prof,n,p,R,PLAIN,col,k=2 if not flat else 1)
    HM.turned(M,[(s*.20,h+s*.20),(s*.62,h+s*.10),(s*1.045,h+s*.018)],n,p,R,PLAIN,(.70,.62,.46),k=1)
    if not flat:
        for k in range(26): a=k*2*np.pi/26; b=(k+.5)*2*np.pi/26; e=np.array([np.cos(a),0,np.sin(a)]); f=np.array([-np.sin(a),0,np.cos(a)]); P=[e*s*.26+[0,h+s*.17,0],e*s*1.0+[0,h+s*.035,0],e*s*.98+[0,h-s*.02,0],e*s*.30+[0,h+s*.03,0]]; M.quad([p+R@np.array(v) for v in P],R@f,PLAIN,(.60,.53,.40))
        if col[0]>.5:
            for k in range(22):
                a=k*2.4+r.uniform(-.2,.2);t=np.sqrt((k+.4)/23)*.93; x,y=H(t); x2,y2=H(min(1,t+.02)); tg=unit(np.array([x2-x,y2-y])); nr=np.array([-tg[1],tg[0]])*(1 if -tg[1]>0 or tg[0]>0 else -1); nr=nr if nr[1]>=-.2 else -nr; nn=unit(np.array([nr[0]*np.cos(a),nr[1],nr[0]*np.sin(a)])); u=unit(np.cross(nn,[.3,.1,1])); w=np.cross(nn,u); e=s*r.uniform(.055,.125)*(1.1-.4*t); HM.soft(M,(e*2,e*.62,e*1.7),p+R@np.array([x*np.cos(a),y,x*np.sin(a)]),R@np.stack([u,nn,w],1),PLAIN,(.86,.82,.70),e=.8,n=3,m=3)
    M.trace=q
def picnic():
    """a checked linen cloth lying on the grass with its folds, and what was brought along"""
    import homeware as HM
    M=Part(63); r=M.rng; n=14; W=1.05; m=n*3
    hh=lambda x,z:.026+.012*np.sin(x*5+z*2)+.009*np.sin(z*7-x*3)+.010*np.exp(-((x*.8+z*.6-.35)/.045)**2)+.008*np.exp(-((x*.7-z*.7+.42)/.05)**2)+.006*np.sin(x*17+3)*np.sin(z*13)
    M.trace=False; g=np.linspace(-W,W,m+1); V=[];N=[];U=[];C=[];F=[];k=0
    for i in range(n):
        for j in range(n):
            X,Z=np.meshgrid(g[i*3:i*3+4],g[j*3:j*3+4],indexing='ij'); X=X+.02*np.sin(Z*4+1);Z=Z+.018*np.sin(X*5); H=hh(X,Z)-.02*np.clip((np.maximum(abs(X),abs(Z))-.98)/.07,0,1); e=1e-3; nn=np.stack([-(hh(X+e,Z)-hh(X-e,Z))/(2*e),np.ones_like(X),-(hh(X,Z+e)-hh(X,Z-e))/(2*e)],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
            c=[(.92,.88,.80),(.62,.17,.13),(.62,.17,.13),(.42,.055,.05)][(i%2)*2+j%2]; V.append(np.stack([X,H,Z],-1).reshape(-1,3)); N.append(nn.reshape(-1,3)); U.append(np.stack([X,Z],-1).reshape(-1,2)/TILE[LINEN]); C.append(np.tile(c,(16,1))); F+=[(k+a*4+b,k+a*4+b+1,k+a*4+b+4) if q==0 else (k+a*4+b+1,k+a*4+b+5,k+a*4+b+4) for a in range(3) for b in range(3) for q in(0,1)]; k+=16
    M.add(np.concatenate(V),np.concatenate(N),np.concatenate(U),F,LINEN,np.concatenate(C)); M.trace=True; M.proxy(BOXV*[W,.012,W]+[0,.02,0],BOXF,PLAIN,(.50,.28,.25)); y=lambda x,z:float(hh(x,z))
    b=Part(3); b.put(HM.basket(.20,.24)); b.path([(.215*np.cos(a),.22+.27*np.sin(a),0) for a in np.linspace(0,np.pi,15)],.012,ROPE,(.80,.62,.44),8,tile=.08); HM.soft(b,(.36,.10,.30),(0,.245,0),mat=LINEN,col=(.90,.86,.78),e=.8,n=8,m=5,wr=.02,seed=2); M.put(b,ry(.4),(.45,y(.45,-.45),-.45))
    for x,z,c in((-.25,.14,(.62,.10,.05)),(-.16,.05,(.66,.15,.06)),(-.30,.03,(.48,.44,.09))): M.put(HM.apple(c,int(100*(x+1))),ry(x*20),(x,y(x,z),z))
    HM.turned(M,[(0,0),(.034,0),(.038,.006),(.038,.14),(.034,.165),(.018,.195),(.0145,.215),(.0145,.250),(.018,.252),(.018,.262),(.013,.263)],30,(-.45,y(-.45,-.40),-.40),mat=GLAZE,col=(.09,.19,.11),k=4,sharp=(1,8)); HM.turned(M,[(.0135,.262),(.0135,.285),(.011,.288),(0,.288)],14,(-.45,y(-.45,-.40),-.40),mat=PAPER,col=(.80,.62,.42),k=2)
    HM.turned(M,[(.0388,.045),(.0390,.047),(.0390,.115),(.0388,.117)],30,(-.45,y(-.45,-.40),-.40),mat=PAPER,col=(.95,.90,.78),k=1)
    o=HM.open_book(); M.put(o,ry(.5),(.06,y(.06,.42)+.004,.42)); M.put(HM.mug((.78,.76,.68),seed=8),ry(1.),(-.46,y(-.46,.30),.30)); M.put(HM.mug((.36,.50,.50),seed=9),ry(2.6),(-.62,y(-.62,.10),.10))
    pl=Part(5); HM.turned(pl,[(0,.004),(.07,.004),(.075,0),(.082,.002),(.112,.016),(.116,.019),(.112,.021),(.080,.009),(0,.009)],40,mat=GLAZE,col=(.86,.84,.76),k=3); r2=np.random.default_rng(4)
    for k in range(3): HM.hewn(pl,(.02-.03*k,.030+.016*k,.01*k),(.10,.018,.085),ry(.4*k)@rz(.25),mat=MORTAR,col=(.92,.72,.46),rng=r2,rough=.003,rd=.02,sub=2,tile=.12)
    M.put(pl,None,(.18,y(.18,.02),.02)); return M
def duck(kind):
    """0 drake, 1 hen, 2 duckling: one smooth skin from tail to bill along a bent spine, folded wings and tail of separate feathers"""
    import homeware as HM; from twigs import strip
    M=Part(64); r=M.rng; M.trace=False; S=np.array([(-.300,.158,.010,.006),(-.262,.146,.044,.018),(-.19,.112,.084,.046),(-.09,.080,.112,.080),(.01,.070,.120,.094),(.095,.074,.110,.095),(.160,.094,.086,.082),(.196,.130,.058,.060),(.202,.168,.041,.044),(.200,.200,.036,.039),(.206,.230,.039,.042),(.224,.252,.0415,.0415),(.250,.258,.039,.037),(.276,.252,.029,.028),(.292,.247,.0195,.019)])
    if kind==2: S=S*[.42,.42,.44,.44]; S[10:]=(S[10:]-[S[10,0],S[10,1],0,0])*[1.35,1.35,1.4,1.4]+[S[10,0],S[10,1]+.004,0,0]
    sm=lambda A,k:HM.spline(A,k); D=sm(S,6); C=D[:,:2]; n=26; tg=np.gradient(C,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); nr=np.stack([-tg[:,1],tg[:,0]],1); sm_=np.linspace(0,1,len(D)); sc=.42 if kind==2 else 1.
    # nr in (z,y): turns with the spine so that the back stays the back
    V=[];U=[];Cc=[];F=[]; arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; w=n+1
    col=lambda z,y,t,s,c:(
        ((.012,.070,.045) if t>.655 else (.62,.60,.55) if t>.625 else (.115,.050,.032) if z>.085-.02*s else (.045,.043,.042) if z<-.20 and s>-.2 else (.60,.58,.54) if z<-.235 else (.36,.35,.33) if s<.35 else (.20,.165,.135)) if kind==0 else
        ((.115,.075,.042) if s>.45 and t>.66 else (.030,.020,.013) if t>.70 and .02<s<.30 and z>.225 else (.24,.17,.10) if t>.60 else (.205,.130,.072) if s>-.35 else (.27,.19,.115)) if kind==1 else
        ((.115,.080,.028) if s>.42 else (.055,.036,.016) if t>.72 and .02<s<.28 else (.52,.37,.13)))
    for i,(z,y,a,b) in enumerate(D):
        for j in range(n+1): th=j*2*np.pi/n; s,c=np.sin(th),np.cos(th); q=1-.10*max(0,-s)*(b>.05*sc) ; V.append((a*c,y+nr[i,1]*b*s*q,z+nr[i,0]*b*s*q)); U.append((j/n*2*np.pi*max(.045*sc,(a+b)/2)/.17/(sc**.5 if sc>.9 else .30),-arc[i]/.17/(sc**.5 if sc>.9 else .42))); k=np.array(col(z/sc,y,sm_[i],s,c),float); Cc.append(k*(1+(r.normal(0,.16) if kind==1 else 0)))
    for i in range(len(D)-1):
        for j in range(n): F+=[(i*w+j,i*w+w+j,i*w+j+1),(i*w+j+1,i*w+w+j,i*w+w+j+1)]
    V=np.array(V); N=blob(None,np.array(F),V); N[::w]=N[n::w]=unit(N[::w]+N[n::w]); c0=np.stack([0*D[:,0],D[:,1],D[:,0]],1).repeat(w,0); N*=np.sign(((V-c0)*N).sum(1,keepdims=True)+1e-9); M.add(V,N,U,F,FEATHER,np.array(Cc)*(1.25 if kind!=2 else 1.0))
    # bill: broad and flat, a nail at the tip
    e=D[-1]; bc=(.42,.36,.075) if kind==0 else (.40,.19,.055) if kind==1 else (.16,.105,.075); bs=1. if kind!=2 else .66; B=sm(np.array([(e[0]-.004*sc,e[1],e[2]*.98,e[3]*.96),(e[0]+.010*sc*bs,e[1]-.003*sc,.0180*sc,.0125*sc),(e[0]+.032*sc*bs,e[1]-.010*sc,.0165*sc,.0070*sc),(e[0]+.052*sc*bs,e[1]-.0135*sc,.0185*sc,.0048*sc),(e[0]+.063*sc*bs,e[1]-.0155*sc,.0145*sc,.0036*sc),(e[0]+.069*sc*bs,e[1]-.0165*sc,.003*sc,.0015*sc)]),4); V=[];F=[];U=[];K=[]; m=16
    for i,(z,y,a,b) in enumerate(B):
        for j in range(m+1): th=j*2*np.pi/m; V.append((a*np.cos(th),y+b*np.sin(th)*(1.2 if np.sin(th)>0 else .8),z)); U.append((j/m*.3,z*4)); K.append(np.array(bc)*(.35 if i>len(B)-5 and abs(np.cos(th))<.45 and np.sin(th)>0 else 1))
    for i in range(len(B)-1):
        for j in range(m): F+=[(i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1),(i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1)]
    V=np.array(V); N=blob(None,np.array(F),V); c0=np.stack([0*B[:,0],B[:,1],B[:,0]],1).repeat(m+1,0); N*=np.sign(((V-c0)*N).sum(1,keepdims=True)+1e-9); M.add(V,N,U,F,LEATHER,np.array(K)*1.5)
    hd=S[11]; er=.0058*(sc*1.25 if kind==2 else 1); 
    for sg in(-1,1): HM.turned(M,[(0,-er),(er*.8,-er*.6),(er,0),(er*.8,er*.6),(0,er)],14,(sg*hd[2]*.93,hd[1]+.006*sc,hd[0]+.010*sc),rz(np.pi/2),GLAZE,(.020,.012,.008),k=2); HM.turned(M,[(er*1.02,-.0006),(er*1.42,0),(er*1.02,.0006)],16,(sg*hd[2]*.945,hd[1]+.006*sc,hd[0]+.010*sc),rz(np.pi/2),PLAIN,(.05,.045,.035) if kind==0 else (.30,.22,.13),k=1)
    if kind==2: return M
    from leaves import LI
    def quill(p,d,up,L,W,c,curl=.12,tw=0.,fold=.10): y=unit(np.asarray(d,float)); z=np.asarray(up,float); z=unit(z-y*(z@y)); x=np.cross(y,z); V,N,T,F=strip(L,W,5,2,fold,curl,tw); sh=np.sin(np.pi*np.clip(T[:,1]*.86+.12,0,1))**.45; V[:,0]*=sh; R=np.stack([x,y,z],1); M.add(V@R.T+p,N@R.T,T,F,BLADE,c,(.55+.45*T[:,1])); 
    pr,se,sp,tl,cv=((.075,.062,.052),(.23,.215,.195),(.030,.055,.26),(.50,.48,.45),(.26,.245,.225)) if kind==0 else ((.075,.055,.038),(.155,.10,.058),(.030,.055,.24),(.30,.22,.14),(.17,.11,.062))
    for sg in(-1,1):
        # shoulder and coverts: a shell laid over the flank
        G=sm(np.array([(.118,.120,.090,.010),(.09,.134,.094,.046),(.02,.140,.098,.062),(-.07,.136,.092,.056),(-.15,.138,.070,.036),(-.20,.146,.052,.012)]),4); V=[];U=[];F=[];K=[]; m=12
        for i,(z,y,x,h) in enumerate(G):
            for j in range(m+1): th=np.linspace(-1.05,1.25,m+1)[j]; V.append((sg*(x*.62+.052*np.cos(th)*min(1,h/.03)),y+h*np.sin(th),z)); U.append((j/m*h*3.2/.17,-z/.17)); K.append(np.array(cv)*(1+r.normal(0,.10 if kind else .03))*(1-.25*(j<2)))
        for i in range(len(G)-1):
            for j in range(m): q=i*(m+1)+j; F+=[(q,q+m+1,q+1),(q+1,q+m+1,q+m+2)]
        V=np.array(V); N=blob(None,np.array(F),V); N*=np.sign((N*np.array([sg,.35,0])).sum(1,keepdims=True)+1e-9); M.add(V,N,U,F,FEATHER,np.array(K)*1.25)
        for k in range(6): t=k/5; quill((sg*(.112-.010*t),.112+.050*t,-.045-.030*t),(sg*(-.10-.05*t),.03+.02*t,-1),(sg,.35+.5*t,0),.125,.036,np.array(sp if 0<k<4 else se)*(1+r.normal(0,.05)),.10)
        for k in range(6): t=k/5; quill((sg*(.088-.008*k),.150+.006*k,-.10-.010*k),(sg*(-.26-.02*k),.10-.012*k,-1),(sg*.75,.8,0),.150+.012*k,.024,np.array(pr)*(1+r.normal(0,.08)),.06)
        for k in range(4): t=k/3; quill((sg*(.050+.028*t),.176-.004*t,.030-.03*k),(sg*(-.02),-.03,-1),(sg*.35,1,0),.150,.042,np.array(se)*(1+r.normal(0,.05)),.16)
    for k in range(9): a=(k-4)/4; quill((a*.030,.146-.004*abs(a),-.225),(a*.42,.16,-1),(0,1,.1),.105-.012*abs(a),.030,np.array(tl)*(1+r.normal(0,.06)),-.10)
    if kind==0:
        for sg in(-1,1): quill((sg*.010,.156,-.232),(sg*.10,.55,-.8),(0,.8,.6),.075,.016,(.02,.022,.022),2.6)
    return M
# ---- small plants. all vertex-coloured, wind weight rises along the stem
from leaves import LI
PAD,PETAL,BLADE=64+LI['pad'],64+LI['petal'],64+LI['blade']
class Fl(Part):
    def stem(s,P,r,col=(.09,.17,.045),n=4): P=np.asarray(P,float); L=np.linspace(0,1,len(P)); tube(s,P,np.linspace(r,r*.6,len(P)),n,PLAIN,col,ao=.45+.55*L,wind=L*.8)
    def leaf(s,b,d,l,w,col,up=(0,1,0),curl=.4,seg=3,w0=0.,ao=(.55,1.),fold=.25):
        b=np.asarray(b,float);d=unit(np.asarray(d,float));x=unit(np.cross(d,up)); V=[];N=[];A=[];W=[];F=[];U=[];q=b.copy();dd=d.copy(); vo=s.rng.random()*.0
        for i in range(seg+1):
            t=i/seg; ww=w*np.sin(np.pi*min(1,.12+.88*t))**.8*(.5 if i==0 else 1)*(0.02 if i==seg else 1); nn=unit(np.cross(x,dd)); nn=nn if nn[1]>-.2 else -nn
            for u in(-1,0,1): V.append(q+x*u*ww/2+nn*abs(u)*ww*fold*.5);N.append(unit(nn-x*u*fold));A.append(ao[0]+(ao[1]-ao[0])*t);W.append(w0+(.9-w0)*t);U.append((.5+u*.5*(ww/w),t))
            dd=unit(dd+np.array([0,-curl/seg,0])); q=q+dd*l/seg
        for i in range(seg):
            for j in(0,1): a=i*3+j; F+=[(a,a+1,a+3),(a+1,a+4,a+3)]
        s.add(V,N,U,F,BLADE,col,A,W)
    def petal(s,c,d,ax,l,w,col,col2=None,cup=.3,seg=2,wd=.85,tipw=.5,nu=1,dish=.22):
        c=np.asarray(c,float);d=unit(d);ax=unit(ax);x=unit(np.cross(ax,d)); V=[];N=[];C=[];F=[];U=[];cols=np.array(col);c2=cols if col2 is None else np.array(col2); us=np.linspace(-1,1,nu+1)
        for i in range(seg+1):
            t=i/seg; ww=w*(.35+.65*np.sin(np.pi*min(1,.5*t+.12)) if i<seg else tipw); p=c+d*l*t+ax*cup*l*t*t; nn=unit(ax-d*cup*2*t)
            for u in us: V.append(p+x*u*ww/2+nn*(u*u*ww*dish*t if nu>1 else 0));N.append(unit(nn-x*u*(dish*2*t if nu>1 else -.25)));C.append(c2+(cols-c2)*min(1,t*1.6));U.append(((u+1)/2,t))
        k=nu+1
        for i in range(seg):
            for j in range(nu): a=i*k+j; F+=[(a,a+1,a+k),(a+1,a+k+1,a+k)]
        s.add(V,N,U,F,PETAL,np.array(C),1.,wd)
def curve3(r,h,lean,n=4): a=r.uniform(0,6.28); d=np.array([np.cos(a),0,np.sin(a)])*lean; t=np.linspace(0,1,n+1)[:,None]; return np.c_[0*t,0*t,0*t]+np.array([0,h,0])*t+d*t**2
def head_axes(P,r,tilt=.5): ax=unit(unit(P[-1]-P[-2])+r.normal(0,tilt,3)*[1,.3,1]); u=unit(np.cross(ax,[.3,.2,1.])); return ax,u,np.cross(ax,u)
def ring(M,c,ax,u,v,n,l,w,col,col2=None,cup=.3,el=0.,a0=0.,**k):
    for i in range(n): a=a0+i*2*np.pi/n; M.petal(c,u*np.cos(a)+v*np.sin(a)+ax*el,ax,l,w,col,col2,cup,**k)
def poppy(r,M,lod):
    for q in range(3 if lod==0 else 2):
        h=r.uniform(.38,.58); P=curve3(r,h,.12)+r.normal(0,.05,3)*[1,0,1]; M.stem(P,.0032,n=3); ax,u,v=head_axes(P,r,.45); c=P[-1]; R=(.72,.055,.028); s=r.uniform(.042,.056)
        if lod==0: ring(M,c,ax,u,v,3,s*1.12,s*1.75,R,(.05,.012,.02),.45,.25,tipw=1.02,seg=4,nu=4); ring(M,c,ax,u,v,3,s*1.05,s*1.65,(.80,.085,.035),(.05,.012,.02),.65,.45,1.05,tipw=1.02,seg=4,nu=4); [M.petal(c+ax*.004,u*np.cos(b)+v*np.sin(b)+ax*1.2,ax,.013,.0022,(.035,.012,.03),None,.2,seg=1,tipw=1.) for b in np.linspace(0,6.28,15)[:-1]]; M.lathe([(0,0),(.005,.001),(.0075,.007),(.008,.011),(.0035,.013),(0,.0125)],11,c,np.stack([u,ax,v],1),PLAIN,(.07,.09,.03))
        else: ring(M,c,ax,u,v,3,s*1.1,s*1.7,(.76,.07,.03),None,.5,.3,seg=1,tipw=.8)
    if lod==0:
        for k in range(8): a=r.uniform(0,6.28); M.leaf((0,.01,0),(np.cos(a),r.uniform(.6,1.4),np.sin(a)),r.uniform(.12,.20),.026,(.10,.18,.055),curl=.9)
def daisy(r,M,lod):
    for q in range(5 if lod==0 else 3):
        h=r.uniform(.16,.34); P=curve3(r,h,.08)+r.normal(0,.07,3)*[1,0,1]; M.stem(P,.0022,n=3); ax,u,v=head_axes(P,r,.3); c=P[-1]; s=r.uniform(.019,.026)
        if lod==0: ring(M,c,ax,u,v,13,s,s*.40,(.84,.84,.80),(.74,.74,.62),-.12,.12,seg=1,tipw=.75); M.lathe([(0,-.001),(s*.40,.001),(s*.32,.006),(0,.009)],8,c,np.stack([u,ax,v],1),PLAIN,(.80,.50,.05))
        else: ring(M,c,ax,u,v,4,s*1.1,s*1.3,(.84,.83,.70),(.82,.55,.10),0,.1,seg=1,tipw=.8)
    if lod==0:
        for k in range(8): a=r.uniform(0,6.28); M.leaf((0,.005,0),(np.cos(a),r.uniform(.3,.9),np.sin(a)),r.uniform(.06,.10),.020,(.09,.17,.05),curl=.8,seg=2)
def cornflower(r,M,lod):
    for q in range(4 if lod==0 else 2):
        h=r.uniform(.34,.58); P=curve3(r,h,.12)+r.normal(0,.06,3)*[1,0,1]; M.stem(P,.0026,(.13,.19,.10),3); ax,u,v=head_axes(P,r,.4); c=P[-1]; s=r.uniform(.020,.027)
        if lod==0:
            M.lathe([(0,-.018),(.006,-.014),(.0075,-.005),(.005,.002)],7,c,np.stack([u,ax,v],1),PLAIN,(.10,.15,.07)); ring(M,c,ax,u,v,9,s*1.25,s*.62,(.09,.14,.72),(.16,.10,.62),.25,.45,seg=1,tipw=.95); ring(M,c,ax,u,v,7,s*.7,s*.4,(.20,.09,.55),None,.6,1.1,.3,seg=1,tipw=.7)
        else: ring(M,c,ax,u,v,3,s*1.4,s*1.8,(.10,.14,.68),None,.3,.4,seg=1,tipw=.9)
    if lod==0:
        for k in range(9): a=r.uniform(0,6.28); M.leaf((0,.02,0),(np.cos(a),r.uniform(1.,2.2),np.sin(a)),r.uniform(.14,.24),.011,(.12,.19,.09),curl=.7,seg=2)
def lupine(r,M,lod):
    for q in range(2 if lod==0 else 1):
        h=r.uniform(.62,.92); P=curve3(r,h,.08,5)+r.normal(0,.06,3)*[1,0,1]; M.stem(P,.0048,(.11,.17,.06),4 if lod==0 else 3); pal=[((.30,.10,.52),(.62,.34,.70)),((.62,.12,.34),(.80,.48,.60)),((.16,.12,.56),(.50,.46,.78))][q if lod==0 else 0]; rows=17 if lod==0 else 6
        for i in range(rows):
            t=.42+.58*i/(rows-1); c=np.array([np.interp(t,np.linspace(0,1,6),P[:,k]) for k in range(3)]); m=6 if lod==0 else 3; rr=(.030*(1-((t-.42)/.58)**1.6)+.005)
            for j in range(m):
                a=j*2*np.pi/m+i*.55; d=np.array([np.cos(a),.35+.5*(t-.4),np.sin(a)]); f=((t-.42)/.58)**.7; M.petal(c+d*[.004,0,.004],d,(0,1,0),rr*(1. if lod==0 else 1.5),rr*(.85 if lod==0 else 1.9),np.array(pal[0])*(1-f*.4)+np.array([.12,.14,.10])*f*.4,pal[1],.55,seg=2 if lod==0 else 1,tipw=.55)
    for k in range(7 if lod==0 else 3): # palmate leaves
        a=r.uniform(0,6.28); L=r.uniform(.10,.24); y=r.uniform(.08,.34); c=np.array([np.cos(a)*L,y,np.sin(a)*L]); 
        if lod==0: M.stem([(0,y*.4,0),c*[.5,.85,.5],c],.0022,n=3)
        for j in range(8 if lod==0 else 3): b=a+j*2*np.pi/(8 if lod==0 else 3); M.leaf(c,(np.cos(b),.30,np.sin(b)),r.uniform(.055,.075),.017 if lod==0 else .05,(.10,.19,.07),curl=.5,seg=2 if lod==0 else 1,w0=.4)
def buttercup(r,M,lod):
    for q in range(5 if lod==0 else 3):
        h=r.uniform(.22,.44); P=curve3(r,h,.12)+r.normal(0,.05,3)*[1,0,1]; M.stem(P,.002,n=3); ax,u,v=head_axes(P,r,.35); s=r.uniform(.013,.018); ring(M,P[-1],ax,u,v,5 if lod==0 else 3,s,s*(1.15 if lod==0 else 1.9),(.86,.62,.03),(.72,.50,.03),.55,.4,seg=1,tipw=.8)
    if lod==0:
        for k in range(9): a=r.uniform(0,6.28); M.leaf((0,.01,0),(np.cos(a),r.uniform(.5,1.6),np.sin(a)),r.uniform(.08,.14),.030,(.10,.19,.045),curl=.9,seg=2)
def bluebell(r,M,lod):
    for q in range(3 if lod==0 else 2):
        h=r.uniform(.26,.38); a=r.uniform(0,6.28); d=np.array([np.cos(a),0,np.sin(a)]); t=np.linspace(0,1,7)[:,None]; P=np.array([0,h,0])*np.sin(t*1.75)/np.sin(1.75)*1.0+d*(.10*t**2.6)+r.normal(0,.04,3)*[1,0,1]; M.stem(P,.0028,(.12,.16,.08),3)
        for j in range(6 if lod==0 else 3):
            c=P[-1]*(1-.09*j*(1 if lod==0 else 2))+P[-3]*.09*j*(1 if lod==0 else 2); o=unit(d+r.normal(0,.6,3)*[1,0,1]); e=c+o*.016-[0,.010,0]; s=.012; ax=np.array([0,-1.,0])+o*.35; ax=unit(ax);u=unit(np.cross(ax,[.2,.1,1]));v=np.cross(ax,u)
            if lod==0: M.lathe([(.002,0),(.0062,.004),(.0066,.013),(.0105,.019)],6,e,np.stack([u,ax,v],1),PLAIN,(.17,.15,.62),wind=.8)
            else: ring(M,e,ax,u,v,3,.022,.022,(.17,.15,.60),None,-.6,1.6,seg=1,tipw=.8)
    for k in range(6 if lod==0 else 2): a=r.uniform(0,6.28); M.leaf((0,0,0),(np.cos(a),r.uniform(.9,2.),np.sin(a)),r.uniform(.18,.28),.013 if lod==0 else .03,(.07,.15,.05),curl=1.0,seg=3 if lod==0 else 2)
def foxglove(r,M,lod):
    h=r.uniform(.95,1.3); P=curve3(r,h,.10,6); M.stem(P,.0075,(.13,.19,.08),5 if lod==0 else 3); rows=16 if lod==0 else 6
    for i in range(rows):
        t=.40+.58*i/(rows-1); c=np.array([np.interp(t,np.linspace(0,1,7),P[:,k]) for k in range(3)]); f=1-((t-.4)/.6)**1.5
        for j in range(3 if lod==0 else 2):
            a=j*2.1+i*.8; o=np.array([np.cos(a),0,np.sin(a)]); ax=unit(o+np.array([0,-.75,0])); u=unit(np.cross(ax,[0,1.,.1]));v=np.cross(ax,u); l=.018+.030*f; 
            if lod==0: M.lathe([(.002,0),(l*.24,l*.25),(l*.30,l*.75),(l*.44,l)],7,c+o*.006,np.stack([u,ax,v],1),PLAIN,np.array([(.62,.16,.42),(.66,.20,.46),(.68,.24,.50),(.78,.52,.66)]),wind=.75)
            else: M.petal(c,ax,(0,1,0),l*1.4,l*1.2,(.64,.18,.44),None,.1,seg=1,tipw=.9)
    for k in range(9 if lod==0 else 4): a=k*2.4; M.leaf((0,.02+.03*k,0),(np.cos(a),.8,np.sin(a)),r.uniform(.17,.26)*(1-.05*k),.075,(.11,.19,.075),curl=1.1,seg=3 if lod==0 else 1)
def fern_far(r,M,lod):
    for k in range(7):
        a=k*2*np.pi/(7)+r.uniform(-.25,.25); L=r.uniform(.50,.85); w=L*.30; o=np.array([np.cos(a),0,np.sin(a)]); x=np.array([-o[2],0,o[0]]); el=r.uniform(.95,1.25); seg=3; V=[];N=[];U=[];A=[];W=[];F=[]; q=np.zeros(3); an=el
        for i in range(seg+1):
            t=i/seg; nn=-o*np.sin(an)+np.array([0,np.cos(an),0]); 
            for u in((-1,0,1) if lod==0 else(-1,1)): V.append(q+x*u*w/2-nn*abs(u)*w*.10);N.append(unit(nn+[0,.3,0]));U.append(((u+1)/2,t));A.append(.40+.6*t);W.append(t*.6)
            an-=1.55/seg*(.5+t); q=q+(o*np.cos(an)+np.array([0,np.sin(an),0]))*L/seg
        m=3 if lod==0 else 2
        for i in range(seg):
            for j in range(m-1): b=i*m+j; F+=[(b,b+1,b+m),(b+1,b+m+1,b+m)]
        M.add(V,N,U,F,F_FERN,np.array([1,1,1])*r.uniform(.85,1.12),A,W)
def fern(r,M,lod):
    """a shuttlecock of fronds, each with its own side leaflets; young ones still curled in the middle"""
    if lod: return fern_far(r,M,lod)
    from twigs import strip
    nf=9
    for k in range(nf+2):
        inner=k>=nf; a=k*2*np.pi/nf+r.uniform(-.22,.22); L=r.uniform(.55,.88)*(.62 if inner else 1); o=np.array([np.cos(a),0,np.sin(a)]); x=np.array([-o[2],0,o[0]]); an=r.uniform(1.05,1.28)+.18*inner; n=17; q=o*.02; P=[q]; D=[]; bend=1.75*r.uniform(.85,1.1)*(.5 if inner else 1); tw=r.uniform(-.25,.25)
        for i in range(n): t=(i+.5)/n; b=an-bend*t**1.35; d=o*np.cos(b)+np.array([0,np.sin(b),0])+x*tw*t*.5; d/=np.linalg.norm(d); D.append(d); q=q+d*L/n; P.append(q)
        P=np.array(P); D=np.array(D+[D[-1]]); c0=np.array([1,1,1])*r.uniform(.84,1.12)
        tube(M,P[::3] if (n%3)==0 else np.r_[P[:-1:3],P[-1:]],np.linspace(.0042,.0012,len(P[::3] if (n%3)==0 else np.r_[P[:-1:3],P[-1:]])),3,PLAIN,(.115,.125,.035),ao=.75,wind=np.linspace(0,.5,len(P[::3] if (n%3)==0 else np.r_[P[:-1:3],P[-1:]])))
        for i in range(3,n+1):
            t=i/n; l=L*max(.045,.250*np.sin(np.pi*min(1,t*.78+.19))**.8*(1.06-t*.80))
            for sd in(-1,1):
                y=x*sd*np.cos(.30+.55*t)+D[i]*np.sin(.30+.55*t)+r.normal(0,.05,3); y/=np.linalg.norm(y); nn=np.cross(x,D[i]); nn=nn if nn[1]>0 else -nn; nn=nn-y*(nn@y)+r.normal(0,.10,3); nn/=np.linalg.norm(nn); xx=np.cross(y,nn); V,N,T,F=strip(l,max(.012*L/.7,l*.40),2,1,.0,r.uniform(.25,.70),0); R=np.stack([xx,y,nn],1)
                M.add(V@R.T+P[i]+D[i]*(.012*(sd>0)),N@R.T,T,F,64+7,c0*(1+r.normal(0,.05)),(.42+.55*t)*np.ones(len(V)),.12+t*.5+T[:,1]*.10)
def tuft(r,M,lod):
    for k in range(5 if lod==0 else 3):
        a=k*np.pi/(5 if lod==0 else 3)+r.uniform(-.2,.2); s=r.uniform(.42,.62); w=s*1.0; d=np.array([np.cos(a),0,np.sin(a)]); n=np.array([-d[2],0,d[0]]); o=n*r.uniform(-.05,.05); le=n*r.uniform(-.12,.12); V=[];N=[];U=[];A=[];W=[]
        for t in((0,.5,1) if lod==0 else(0,1)):
            for u in(-1,1): V.append(o+d*u*w/2+np.array([0,s*t,0])+le*t*t);N.append(unit(n*.35+[0,1,0]));U.append(((u+1)/2,t));A.append(.35+.65*t);W.append(t*.9)
        F=[(0,1,2),(1,3,2),(2,3,4),(3,5,4)] if lod==0 else[(0,1,2),(1,3,2)]; M.add(V,N,U,F,F_GRASS,(1,1,1),A,W)
def reed(r,M,lod):
    for k in range(9 if lod==0 else 4):
        c=r.normal(0,.16,3)*[1,0,1]; h=r.uniform(1.3,2.0); P=curve3(r,h,.12,4)+c; M.stem(P,.006 if lod==0 else .010,(.20,.25,.09),3)
        if k%2==0 or lod: b=P[-1]; ax,u,v=head_axes(P,r,.05); M.lathe([(0,-.17),(.014,-.16),(.0155,-.09),(.014,-.02),(0,-.01)],7 if lod==0 else 4,b,np.stack([u,ax,v],1),PLAIN,(.15,.075,.035),wind=.8)
    for k in range(16 if lod==0 else 6): a=r.uniform(0,6.28);c=r.normal(0,.17,3)*[1,0,1]; M.leaf(c,(np.cos(a)*.28,1.6,np.sin(a)*.28),r.uniform(.9,1.6),.026 if lod==0 else .05,np.array([.17,.25,.075])*r.uniform(.8,1.2),curl=.55,seg=4 if lod==0 else 2,ao=(.4,1))
def lily(r,M,lod):
    for k in range(5 if lod==0 else 4):
        a=k*2.4+r.uniform(-.3,.3);d=.17*np.sqrt(k+.2)*2.1; c=np.array([np.cos(a)*d,.012+.004*k,np.sin(a)*d]); R=r.uniform(.13,.21); g=np.array([.085,.165,.060])*r.uniform(.8,1.2)*np.array([r.uniform(.9,1.5),1,1]); n=6 if lod==0 else 2; a0=r.uniform(0,6); G=np.linspace(-1,1,n+1); X,Z=np.meshgrid(G,G,indexing='ij'); rr=np.hypot(X,Z); H=.006*rr**2+.010*np.clip(rr-.72,0,1)**2*8+(.004*np.sin(X*5+k)*np.sin(Z*4)); cs,sn=np.cos(a0),np.sin(a0)
        gx,gz=np.gradient(H,G*R,G*R); V=np.stack([(X*cs-Z*sn)*R,H,(X*sn+Z*cs)*R],-1).reshape(-1,3)+c; N=np.stack([-(gx*cs-gz*sn),np.ones_like(H),-(gx*sn+gz*cs)],-1).reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True); F=[]
        for i in range(n):
            for j in range(n): q=i*(n+1)+j; F+=[(q,q+1,q+n+1),(q+1,q+n+2,q+n+1)]
        M.add(V,N,np.stack([(X+1)/2,(Z+1)/2],-1).reshape(-1,2),F,PAD,g*1.1,1.,0.)
    c=np.array([.12,.02,.05]); u,v,ax=np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]); w0,w1=(.86,.80,.80),(.80,.48,.56)
    if lod==0:
        for n,l,el,cu in((9,.075,.25,.35),(8,.066,.75,.35),(6,.050,1.6,.25)): ring(M,c,ax,u,v,n,l,l*.46,w0,w1,cu,el,el,seg=3,wd=0.,tipw=.30,nu=2,dish=.35)
        M.lathe([(0,.0),(.014,.004),(.016,.022),(0,.026)],8,c,None,PLAIN,(.85,.58,.08))
    else: ring(M,c,ax,u,v,5,.075,.06,w0,w1,.4,.5,seg=1,wd=0.,tipw=.2)
def shrooms(r,M,lod):
    for k in range(4 if lod==0 else 2): shroom(M,(r.normal(0,.09),-.01,r.normal(0,.09)),r.uniform(.028,.055),(.60,.05,.03) ,r)
def heath(r,M,lod): # lavender-like clump
    for k in range(26 if lod==0 else 8):
        a=r.uniform(0,6.28);t=r.uniform(0,1); d=np.array([np.cos(a)*t*.55,1,np.sin(a)*t*.55]); h=r.uniform(.30,.46); P=np.array([(0,0,0),d*h*.5,d*h]); M.stem(P,.002 if lod==0 else .004,(.15,.20,.10),3); n=6 if lod==0 else 2
        for i in range(n):
            c=P[-1]*(.72+.28*(i+1)/n); 
            for j in range(4 if lod==0 else 3): b=j*1.57+i*.7; M.petal(c,(np.cos(b),.7,np.sin(b)),(0,1,0),.012 if lod==0 else .022,.011 if lod==0 else .026,(.30,.17,.56),(.22,.13,.42),.2,seg=1,tipw=.6)
    for k in range(16 if lod==0 else 6): a=r.uniform(0,6.28); M.leaf((0,0,0),(np.cos(a),r.uniform(.8,2.),np.sin(a)),r.uniform(.12,.22),.009 if lod==0 else .025,(.17,.22,.13),curl=.4,seg=2 if lod==0 else 1)
FLORA=dict(poppy=poppy,daisy=daisy,cornflower=cornflower,lupine=lupine,buttercup=buttercup,bluebell=bluebell,foxglove=foxglove,fern=fern,tuft=tuft,reed=reed,lily=lily,shrooms=shrooms,heath=heath)
if __name__=='__main__': pass
