"""Tileable surface sheets. Loose materials (turf, litter, pebbles) are thousands of modelled pieces dropped into a wrapping tile; bark, rock and wood are height fields."""
import numpy as np, multiprocessing as mp
from PIL import Image
from scipy.ndimage import gaussian_filter
from raster import *; from noise import *; import foliage_tex as FT
import os
T=int(os.environ.get('TEX','1024'))
def G(n=T): v,u=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij'); return u,v
def F(u,v,f,o,s,g=.5): return fbm(u*f,v*f,o+(1 if T>512 else 0),s,2.0,g,int(f))
def hnorm(h,k): # h in tile units
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*T/2*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*T/2*k; n=np.stack([-gx,-gy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def aoh(h,amt,sig=(2,6,14)):
    sig=[x*T/512 for x in sig]
    a=np.zeros_like(h)
    for s in sig: a+=np.clip((gaussian_filter(h,s,mode='wrap')-h)/s*T,0,3)
    return np.exp(-a*amt)
def col(*c): return np.array(c,float)
def pack(a,n,h):
    h=h-np.percentile(h,1); h=h/max(np.percentile(h,99),1e-9); return np.clip(a,0,1),np.dstack([n[...,0]*.5+.5,-n[...,1]*.5+.5,np.clip(h,0,1)])
def blades(C,rng,n,L,w,cols,z0,flat=.5,var=.18):
    V=[];N=[];K=[]
    for i in range(n):
        p=np.array([rng.random(),rng.random(),z0*rng.random()]); a=rng.uniform(0,6.283); l=L*rng.uniform(.5,1.2); d=np.array([np.cos(a),np.sin(a),0]); s=np.array([-d[1],d[0],0])*w*rng.uniform(.7,1.3); up=np.array([0,0,1.]); c=cols[rng.integers(len(cols))]*(1+rng.normal(0,var)); bend=rng.uniform(-.6,.6)
        q=[p]; 
        for k in range(4): t=(k+1)/4; d2=d*np.cos(bend*t)+np.array([-d[1],d[0],0])*np.sin(bend*t); q.append(q[-1]+(d2*flat+up*(1-flat)*(1-1.35*t))*l/4)
        W=[1,.95,.75,.45,.04]; tl=rng.uniform(-.5,.5)
        for k in range(4):
            a0,b0,c0,d0=q[k]-s*W[k],q[k]+s*W[k],q[k+1]-s*W[k+1],q[k+1]+s*W[k+1]; nn=up+s/np.linalg.norm(s)*tl-d*.4*(1-1.35*(k/4)); n1=nn+s/np.linalg.norm(s)*.5; n0=nn-s/np.linalg.norm(s)*.5
            V+=[[a0,b0,c0],[b0,d0,c0]]; N+=[[n0,n1,n0],[n1,n1,n0]]; sh=.60+.13*k; K+=[c*sh,c*sh]
    C.draw(np.array(V),np.array(N),tint=np.clip(np.array(K),0,1),rough=.7)
def stones(C,rng,n,rmin,rmax,cols,z=0,flat=.6,var=.12,rough=.7):
    P,Fc=ball(12,8); V=[];N=[];K=[]
    for i in range(n):
        r=rmin*(rmax/rmin)**(rng.random()**1.6); s=np.array([rng.uniform(.75,1.2),rng.uniform(.6,.95),flat*rng.uniform(.7,1.1)]); R=rotm((0,0,1),rng.uniform(0,6.28))@rotm((1,0,0),rng.normal(0,.25)); d=1+.16*np.sin(P@rng.normal(0,2.2,3)+rng.uniform(0,6))+.08*np.sin(P@rng.normal(0,4,3)); Q=(P*d[:,None])*s*r; c=np.array([rng.random(),rng.random(),z+r*.18*rng.uniform(-.5,1)]); NN=(P/s); NN/=np.linalg.norm(NN,axis=1,keepdims=True); Q=Q@R.T+c; NN=NN@R.T; k=cols[rng.integers(len(cols))]*(1+rng.normal(0,var)); V.append(Q[Fc]);N.append(NN[Fc]);K.append(np.tile(k,(len(Fc),1)))
    C.draw(np.concatenate(V),np.concatenate(N),tint=np.clip(np.concatenate(K),0,1),rough=rough)
def leaves(C,rng,n,size,cols,z,kinds,var=.2):
    for i in range(n):
        l=size*rng.uniform(.6,1.25); a=rng.uniform(0,6.28); tr=FT.strip(l,l*rng.uniform(.6,.95),5,rng.uniform(-.4,.5),rng.uniform(-1.2,1.2),rng.uniform(-.8,.8)); R=FT.frame((np.cos(a),np.sin(a),rng.uniform(-.1,.1)),(rng.normal(0,.35),rng.normal(0,.35),1)); V=tr[0]@R.T+np.array([rng.random(),rng.random(),z*rng.uniform(.4,1.2)]); k=cols[rng.integers(len(cols))]*(1+rng.normal(0,var)); m=len(V)
        C.draw(V,tr[1]@R.T,tr[2],np.full(m,FT.TI[kinds[rng.integers(len(kinds))]]),np.tile(np.clip(k,0,3),(m,1)),.75,GREY)
g=FT.TEX.copy(); lum=g[...,:3].mean(-1,keepdims=True); lum=lum/lum[g[...,3]>0].mean(); GREY=np.concatenate([np.repeat(lum,3,-1),g[...,3:]],-1)
def sticks(C,rng,n,L,w,cols,z):
    P,Fc=ball(6,4)
    for i in range(n):
        l=L*rng.uniform(.3,1.2); a=rng.uniform(0,6.28); k=5; x=np.linspace(-.5,.5,k)*l; y=rng.normal(0,.03,k)*l; R=rotm((0,0,1),a); c=np.array([rng.random(),rng.random(),z]); co=cols[rng.integers(len(cols))]*(1+rng.normal(0,.2)); r=w*rng.uniform(.6,1.4)
        for j in range(k-1):
            V=[];N=[]
            A=np.array([x[j],y[j],0]);B=np.array([x[j+1],y[j+1],0]);d=(B-A)/np.linalg.norm(B-A);s=np.array([-d[1],d[0],0])
            for t0,t1 in ((-1.2,-.4),(-.4,.4),(.4,1.2)):
                n0=s*np.sin(t0)+np.array([0,0,np.cos(t0)]);n1=s*np.sin(t1)+np.array([0,0,np.cos(t1)]); V+=[[A+n0*r,A+n1*r,B+n0*r],[A+n1*r,B+n1*r,B+n0*r]];N+=[[n0,n1,n0],[n1,n1,n0]]
            C.draw((np.array(V)@R.T)+c,np.array(N)@R.T,tint=np.tile(np.clip(co,0,1),(6,1)))
def soil(C,seed,c0,c1,f=6,amp=.012):
    n=C.n; u,v=G(n); h=F(u,v,f,6,seed)*amp; k=np.clip(.5+F(u,v,f*2,5,seed+9)*.9,0,1)[...,None]; C.z[:]=h*n; C.a[:]=c0*(1-k)+c1*k; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*n/2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*n/2; C.nm[...,0]=-gx;C.nm[...,1]=-gy;C.nm[...,2]=1; C.nm/=np.linalg.norm(C.nm,axis=-1,keepdims=True); C.c[:]=1
def fin(C,ao=.5,mixn=1):
    a,n,z,c,r=C.down(); a=a*(aoh(z,ao)[...,None]*.85+.15); l=a.mean(-1); from scipy.ndimage import gaussian_filter as GF; b=GF(l,l.shape[0]/22,mode='wrap'); return pack(a*np.clip(l.mean()/b,.7,1.4)[...,None]**.9,n,z) # no light and dark patches that would show as a grid
def turf():
    r=np.random.default_rng(1); C=Canvas(T,2,True); soil(C,3,col(.17,.17,.08),col(.24,.23,.11),5,.01); g=[col(.31,.42,.14),col(.36,.46,.16),col(.27,.39,.13),col(.41,.48,.19)]
    blades(C,r,5200,.085,.0030,[x*.62 for x in g],.010,.75); blades(C,r,5200,.090,.0028,g,.035,.7); blades(C,r,420,.10,.0024,[col(.58,.53,.31),col(.52,.50,.26)],.045,.8)
    for i in range(170): # clover
        c=np.array([r.random(),r.random(),.055]);s=r.uniform(.011,.017);a0=r.uniform(0,6)
        for k in range(3): a=a0+k*2.094; tr=FT.strip(s,s*1.15,3,.3,.4); R=FT.frame((np.cos(a),np.sin(a),.1),(r.normal(0,.2),r.normal(0,.2),1)); m=len(tr[0]); C.draw(tr[0]@R.T+c,tr[1]@R.T,tr[2],np.full(m,FT.TI['beech']),np.tile(col(.30,.46,.16)*r.uniform(.85,1.15),(m,1)),.7,GREY)
    return fin(C,.35)
def litter():
    r=np.random.default_rng(2); C=Canvas(T,2,True); soil(C,13,col(.15,.11,.07),col(.23,.17,.11),5,.014)
    br=[col(.36,.23,.12),col(.42,.28,.14),col(.30,.19,.11),col(.48,.34,.17),col(.27,.18,.12)]
    leaves(C,r,520,.085,[x*.7 for x in br],.004,['beech','oak','maple','hazel']); sticks(C,r,60,.22,.0032,[col(.25,.19,.14),col(.33,.27,.20)],.010); leaves(C,r,430,.085,br,.014,['beech','oak','maple','hazel','birch']); 
    blades(C,r,2600,.036,.0011,[col(.42,.27,.13),col(.35,.22,.11),col(.30,.20,.10)],.022,.95); sticks(C,r,26,.26,.0036,[col(.29,.23,.17),col(.38,.32,.25)],.024); leaves(C,r,60,.08,[col(.55,.38,.15),col(.50,.42,.17)],.024,['beech','birch','maple'])
    return fin(C,.45)
def dirt():
    r=np.random.default_rng(3); C=Canvas(T,2,True); soil(C,23,col(.40,.315,.215),col(.505,.41,.295),4,.012); stones(C,r,900,.0022,.0065,[col(.50,.43,.34),col(.43,.37,.30),col(.56,.50,.41)],.002,.6); stones(C,r,70,.007,.017,[col(.50,.46,.39),col(.44,.40,.34),col(.58,.53,.45)],.001,.5)
    blades(C,r,130,.05,.0016,[col(.50,.42,.24),col(.42,.33,.19)],.012,.95); leaves(C,r,14,.05,[col(.45,.31,.17),col(.52,.39,.2)],.010,['birch','beech']); return fin(C,.35)
def pebble():
    r=np.random.default_rng(4); C=Canvas(T,2,True); soil(C,33,col(.36,.32,.26),col(.46,.41,.33),6,.006); p=[col(.50,.49,.46),col(.42,.42,.42),col(.57,.53,.47),col(.36,.37,.39),col(.60,.56,.52),col(.48,.41,.35),col(.66,.64,.61)]
    stones(C,r,2600,.004,.010,p,.000,.65); stones(C,r,620,.012,.026,p,.004,.62); stones(C,r,95,.026,.052,p,.002,.55); return fin(C,.38)
def rock():
    u,v=G(); wx=F(u,v,3,5,41); wy=F(u,v,3,5,42); r=1-np.abs(F(u+.12*wx,v+.12*wy,3,5,43,.48))*2.4; r=np.clip(r,0,1); cr=ss(.86,1,r); f1=F(u+.05*wy,v+.05*wx,5,6,46,.55); d1,d2,i1=worley(u*5+wx*.9,v*5+wy*.9,44,5); pl=(i1-.5)*ss(0,.12,d2-d1); st=np.abs(((v*9+u*2+wx*1.6)%1)-.5)*2
    h=.040*f1+.016*pl-.012*cr+.005*st+.006*F(u,v,20,5,47,.6)
    k=np.clip(.5+.8*F(u,v,4,5,48),0,1)[...,None]; a=col(.385,.38,.37)*(1-k)+col(.545,.53,.50)*k; a=a*(1+.10*pl[...,None]+.22*F(u,v,24,5,49,.6)[...,None]-.35*cr[...,None]); li=ss(.16,.40,F(u,v,7,5,50))[...,None]; a=a*(1-li*.5)+col(.60,.605,.53)*li*.5; li2=ss(.30,.44,F(u,v,9,5,57))[...,None]; a=a*(1-li2*.45)+col(.50,.43,.27)*li2*.45
    return pack(a*(aoh(h,.22)[...,None]*.8+.2),hnorm(h,.9),h)
def moss():
    r=np.random.default_rng(6); C=Canvas(T,2,True); n=C.n; u,v=G(n); d,_,_=worley(u*7,v*7,61,7); b=np.clip(1-d*1.2,0,1); soil(C,63,col(.13,.17,.06),col(.20,.25,.08),6,.006); C.z+=b*.045*n
    V=[];N=[];K=[]
    for i in range(9000):
        x,y=r.random(),r.random(); zz=b[int(y*n),int(x*n)]*.045; c=np.array([x,y,zz+.006*r.random()]); a=r.uniform(0,6.28); s=r.uniform(.006,.011); k=(col(.34,.42,.11) if r.random()<.6 else col(.27,.36,.10))*(.62+.5*zz/.045)*(1+r.normal(0,.14))
        for m in range(5): t=a+m*1.257; dd=np.array([np.cos(t),np.sin(t),-.25]); s2=np.array([-dd[1],dd[0],0])*.26; V+=[[c-s2*s,c+s2*s,c+dd*s]]; q=np.array([dd[0]*.5,dd[1]*.5,1]); N+=[[q,q,q]]; K+=[k]
    C.draw(np.array(V),np.array(N),tint=np.clip(np.array(K),0,1)); return fin(C,.30)
def bark_oak():
    u,v=G(); x=u*9+.55*F(u,v,4,4,74); y=v*2+.35*F(u,v,5,3,75); r1=1-np.abs(fbm2(x,y,2,76,9,2,.45))*2.6; r2=1-np.abs(fbm2(x*2+.3,y*2,2,78,18,4,.5))*2.6; r1=np.clip(r1,0,1); r2=np.clip(r2,0,1); fur=np.maximum(ss(.45,1,r1),.55*ss(.55,1,r2)); brk=ss(.80,1,np.clip(1-np.abs(fbm2(u*6+.5*F(u,v,5,3,71),v*7+x*.35*0,2,79,6,7))*3,0,1))*.55; fur=np.maximum(fur,brk*(1-fur))
    pl=1-fur; h=.030*pl+.006*F(u,v,24,5,77,.6)+.005*fbm2(u*40,v*8,3,70,40,8); k=np.clip(pl,0,1)[...,None]; a=col(.15,.115,.09)*(1-k)+col(.415,.355,.295)*k; a*=(1+.20*F(u,v,20,5,79)[...,None]+.16*fbm2(u*40,v*8,3,70,40,8)[...,None]); g=ss(.1,.4,F(u,v,5,4,80))[...,None]*.25; a=a*(1-g)+col(.33,.37,.22)*g
    return pack(a*(aoh(h,.16)[...,None]*.8+.2),hnorm(h,.9),h)
def worley2(x,y,px,py,s):
    """periodic worley with separate periods"""
    X=x.ravel();Y=y.ravel(); d1=np.full(X.size,9.);d2=d1.copy();I=np.zeros(X.size); ix=np.floor(X).astype(int);iy=np.floor(Y).astype(int); r=np.random.default_rng(s); jx=r.random((py,px));jy=r.random((py,px));id=r.random((py,px))
    for dy in(-2,-1,0,1,2):
        for dx in(-2,-1,0,1,2):
            cx=ix+dx;cy=iy+dy;a=cy%py;b=cx%px;d=np.hypot(cx+.1+.8*jx[a,b]-X,(cy+.1+.8*jy[a,b]-Y)); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); I=np.where(m,id[a,b],I); d1=np.where(m,d,d1)
    return d1.reshape(x.shape),d2.reshape(x.shape),I.reshape(x.shape)
def bark_birch():
    u,v=G(); r=np.random.default_rng(8); base=col(.83,.81,.76); a=np.ones((T,T,3))*base*(1+.06*F(u,v,5,4,81)[...,None]); h=.002*F(u,v,8,4,82)
    def dash(n,lx,ly,dk,co,dh):
        nonlocal a,h
        for i in range(n):
            cx,cy=r.random(),r.random(); l=lx*r.uniform(.4,1.4); w=ly*r.uniform(.6,1.4); du=(u-cx+.5)%1-.5; dv=(v-cy+.5)%1-.5; q=(np.abs(du)/l)**2.4+((dv+.004*np.sin(du*60+i))/w)**2; m=np.exp(-q*1.6)*(.8+.5*F(u,v,24,3,83)); m=np.clip(m,0,1)*dk; a=a*(1-m[...,None])+col(*co)*m[...,None]; h=h+dh*m
    dash(190,.045,.0035,.75,(.36,.30,.25),.0016); dash(26,.13,.0045,.7,(.42,.35,.29),.002)
    for i in range(9): # dark scars
        cx,cy=r.random(),r.random(); du=(u-cx+.5)%1-.5; dv=(v-cy+.5)%1-.5; w0=r.uniform(.03,.10); q=np.sqrt((du/w0)**2+((dv-np.abs(du)*.5)/(w0*.34))**2)+.9*F(u,v,14,4,84+i); m=ss(1.05,.35,q)*.92; a=a*(1-m[...,None])+col(.12,.105,.095)*(1+.5*F(u,v,30,4,85)[...,None])*m[...,None]; h=h+.010*m*(1+F(u,v,18,4,86))
    pe=ss(.24,.30,F(u,v,4,4,87))*.35; a=a*(1-pe[...,None])+col(.78,.63,.50)*pe[...,None]; return pack(a,hnorm(h,1.),h)
def bark_pine():
    u,v=G(); x=u*8+.7*F(u,v,4,4,91); y=v*5+.6*F(u,v,4,4,92); d1,d2,i=worley2(x,y,8,5,93); e=d2-d1; p=ss(.02,.26,e); d3,d4,i2=worley2(x*2.0+.6*F(u,v,9,3,90),y*2.0,16,10,97); p2=ss(.0,.22,d4-d3); lay=F(u,v,8,5,94); st=np.floor((lay*2.2+i*2)*2)/2; st=st-np.floor(st); h=.018*p*(.7+.5*i)+.007*p2*p+.006*st*p+.004*F(u,v,28,4,95); k=(p*(.65+.35*p2))[...,None]
    a=col(.17,.115,.085)*(1-k)+(col(.44,.305,.22)*(1-st[...,None]*.6)+col(.49,.40,.325)*st[...,None]*.6)*k; a*=(1+.22*(i-.5)[...,None]+.16*(i2-.5)[...,None]+.20*F(u,v,22,5,96)[...,None]); return pack(a*(aoh(h,.16)[...,None]*.8+.2),hnorm(h,.8),h)
def wood():
    u,v=G(); ph=np.zeros_like(u); w=F(u,v,2,4,101)*.22+.03*np.sin(v*6.283*2); x=u+w*.35; g1=fbm(x*26,v*2,4,102,2.,.5,0); rings=np.sin((x*13+1.2*F(u,v,2,3,103))*6.283); 
    fine=np.zeros_like(u); r=np.random.default_rng(10)
    n1=r.normal(0,1,(T,T)); fine=gaussian_filter(n1,(26,.7),mode='wrap'); fine/=fine.std(); mid=gaussian_filter(r.normal(0,1,(T,T)),(60,2.2),mode='wrap'); mid/=mid.std()
    crack=ss(1.9,2.7,gaussian_filter(r.normal(0,1,(T,T)),(40,.9),mode='wrap')/gaussian_filter(r.normal(0,1,(T,T)),(40,.9),mode='wrap').std())
    a=col(.50,.415,.325)*(1+.085*rings+.075*fine+.09*mid)[...,None]; h=.0012*rings+.0012*fine-.006*crack
    for i in range(5):
        cx,cy=r.random(),r.random(); du=((u-cx+.5)%1-.5)/.030; dv=((v-cy+.5)%1-.5)/.045; q=np.hypot(du,dv); m=np.exp(-q**2*1.1); a=a*(1-m[...,None]*.72)+col(.23,.155,.10)*m[...,None]*.72; a*=(1-.10*(np.sin(q*9)*np.exp(-q*.7))[...,None]); h+=.0015*np.sin(q*8)*np.exp(-q)
    a*=(1-.62*crack[...,None]); return pack(a,hnorm(h,1.4),h)
def endgrain():
    u,v=G(); x=u-.5;y=v-.5; r=np.hypot(x,y)*(1+.05*F(u,v,3,4,111)); th=np.arctan2(y,x); s=np.sin(r*2*np.pi*24+1.4*F(u,v,4,4,112)); cr=np.zeros_like(u); rg=np.random.default_rng(3)
    for i in range(9): a0=rg.uniform(-np.pi,np.pi); d=np.abs(np.angle(np.exp(1j*(th-a0))))*r; cr=np.maximum(cr,np.exp(-(d/.0035)**2)*ss(.02,.12,r)*(r<rg.uniform(.25,.5)))
    a=col(.60,.47,.32)*(1+.13*s+.10*F(u,v,9,5,113)-.35*ss(.30,.5,r))[...,None]*(1-.6*cr[...,None]); h=.0015*s-.006*cr; return pack(a,hnorm(h,1.2),h)
def masonry():
    rg=np.random.default_rng(12); C=Canvas(T,2,True); soil(C,121,col(.50,.47,.41),col(.58,.55,.48),8,.006); rows=6; P,Fc=ball(14,10); cols=[col(.50,.48,.44),col(.44,.42,.39),col(.56,.52,.45),col(.47,.43,.37),col(.40,.40,.40),col(.59,.56,.50)]
    for r in range(rows):
        n=rg.integers(3,5); w=rg.uniform(.7,1.3,n); w/=w.sum(); x=rg.random()
        for k in w:
            hh=1/rows; cx=x+k/2; cy=(r+.5)*hh+rg.normal(0,.004); sx=k*.485;sy=hh*.465; e=.42; Q=np.sign(P)*np.abs(P)**e; Q=Q/np.max(np.abs(Q),axis=0)*np.array([sx,sy,.040*rg.uniform(.7,1.3)]); Q+=.006*np.sin(P@rg.normal(0,3,3))[:,None]*P; NN=P/np.array([sx,sy,.05])**.6; NN/=np.linalg.norm(NN,axis=1,keepdims=True); co=cols[rg.integers(6)]*(1+rg.normal(0,.07)); C.draw(Q[Fc]+np.array([cx,cy,.0]),NN[Fc],tint=np.tile(co,(len(Fc),1))); x+=k
    a,n,z,c,rr=C.down(); u,v=G(); hh=.006*F(u,v,14,5,122,.6)+.003*F(u,v,40,3,123); z=z+hh; a=a*(1+.22*F(u,v,16,5,124)[...,None]); n=n+hnorm(hh,1.)-np.array([0,0,1.]); n/=np.linalg.norm(n,axis=-1,keepdims=True); return pack(a*(aoh(z,.35)[...,None]*.85+.15),n,z)
NAMES=['turf','litter','dirt','pebble','rock','moss','bark_oak','bark_birch','bark_pine','beam','endgrain','stone','plank','log','board','shake']
def run(n): return globals()[n]()
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        for n in sys.argv[1:]: a,b=globals()[n](); np.savez(os.environ.get('GT','build')+'/g_%s.npz'%n,A=a.astype('f4'),N=b.astype('f4'))
        sys.exit()
    R=[np.load('build/g_%s.npz'%n) for n in NAMES]
    A=np.stack([r['A'] for r in R]); N=np.stack([r['N'] for r in R]); np.savez_compressed('build/ground.npz',A=A,N=N); print([tuple(np.round(a.mean((0,1)),2)) for a in A])
    L=np.array([-.5,.5,.72]); L/=np.linalg.norm(L); S=np.zeros((T*4,T*4,3))
    for i in range(16):
        nx=N[i,...,0]*2-1;ny=N[i,...,1]*2-1;nz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1)); s=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1); y,x=(i//4)*T,(i%4)*T; S[y:y+T,x:x+T]=A[i]**2.2*(s*1.5+.25)[...,None]
    Image.fromarray((np.clip(S,0,1)**(1/2.2)*255).astype('u1')).resize((T*2,T*2)).save('shots/ground.png')
