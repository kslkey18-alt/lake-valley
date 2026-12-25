"""One leaf at a time: 512 px pictures of single leaves (colour, veins as relief, outline), used on real leaf geometry close to the eye and to paint the twig sheets."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from noise import fbm, ss
LAYERS=['maple','oak','birch','hazel','willow','cherry','beech','pinna','flower','spray','tuft','twig','pad','petal','blade']; LI={k:i for i,k in enumerate(LAYERS)}
def areoles(S,n,seed,ax=1.):
    """the fine net between the veins: edges of a cell pattern, 0..1"""
    r=np.random.default_rng(seed); g=np.stack(np.meshgrid(np.arange(n),np.arange(n),indexing='ij'),-1).reshape(-1,2); p=(g+r.uniform(.1,.9,g.shape))/n; y,x=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S,indexing='ij'); d,_=cKDTree(p*[ax,1]).query(np.stack([y*ax,x],-1).reshape(-1,2),k=2); return np.exp(-((d[:,1]-d[:,0])*n/.16)**2).reshape(S,S)
#      outline: width at the widest, where, how pointed base/tip | base colour | veins, slope, curve | teeth
SPEC=dict(oak=(.98,.60,.9,.62,(.255,.385,.115),7,.55,.10,'lobes'),birch=(.98,.36,.62,1.30,(.34,.485,.15),7,.62,.05,'teeth'),hazel=(.98,.56,.50,.62,(.275,.43,.14),8,.62,.05,'teeth'),willow=(.98,.42,.70,1.15,(.39,.50,.215),22,1.6,.5,None),cherry=(.98,.52,.72,.85,(.30,.44,.14),9,.62,.12,'fine'),beech=(.98,.48,.62,.80,(.285,.44,.135),8,.70,.02,'wave'))
def blade(kind,S=1024):
    y,x=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S*2-1,indexing='ij'); u,v=x,y; sd=LAYERS.index(kind)*7+1
    big=fbm(u*2+sd,v*4,4,sd); fine=fbm(u*22,v*36,4,sd+1); net=areoles(S,46,sd); net2=areoles(S,110,sd+3)
    if kind=='maple':
        P=np.stack([u*.60,v-.27],-1); m=np.full_like(u,-1.); ve=np.zeros_like(u); sec=np.zeros_like(u); bul=np.zeros_like(u)
        for a,L,W in((0,.72,.165),(.78,.62,.150),(-.78,.62,.150),(1.62,.40,.115),(-1.62,.40,.115)):
            d=np.array([np.sin(a),np.cos(a)]); t=(P@d)/L; q_=(P@np.array([d[1],-d[0]])); s=np.abs(q_)/W; tt=np.clip(t,0,1)
            prof=np.where(t<.42,.62+.95*tt,1.02*np.clip(1-(tt-.42)/.58,0,1)**.80); th=np.abs(((t*3.4+.25)%1)-.5)*2; prof=prof+.36*np.clip(1-th,0,1)**1.3*(t<.93)*(t>.18)-.10+.05*np.abs(((t*17)%1)-.5)
            k=np.where((t>-.06)&(t<1),prof-s,-1); m=np.maximum(m,k*W); ve=np.maximum(ve,np.exp(-(q_/(.0085*(1.25-tt)))**2)*(t>0)*(t<.985)); r=(t*L-np.abs(q_)*.80)*10.5; dd=np.abs(r-np.round(r))/10.5; on=(k>0)*(t>0); sec=np.maximum(sec,np.exp(-(dd/.0042)**2)*on*np.clip(k*W/.02,0,1)); bul=np.maximum(bul,np.cos(r*2*np.pi)*-.5*on+.0)
        px=S*.5; A=np.clip(m*px*.9+.5,0,1); stem=np.exp(-(u/.018)**4)*(v<.30); A=np.maximum(A,(np.abs(u)<.026)*(v<.28)); edge=np.exp(-np.clip(m,0,1)/.018); base=np.array([.275,.43,.125]); ve=np.maximum(ve,stem)
    else:
        W,pk,p,q,base,nv,sl,cu,rim=SPEC[kind]; base=np.array(base); v0=.12 if kind not in('willow',) else .06; t=np.clip((v-v0)/(1-v0),1e-4,1-1e-4); e=pk/(1-pk); w=t**p*(1-t)**(q); w/=w[:,0].max(); w=w**(1.0 if kind!='hazel' else .86); w=w*W
        if kind=='birch': w=np.where(t<.36,W*np.sin(np.clip(t/.36,0,1)*np.pi/2)**.55,W*(1-(t-.36)/.64)**1.08)
        if kind=='oak': w=w*(.82+.19*np.cos((t*nv+.12)*2*np.pi*.78+.35*np.sign(u))*ss(.02,.16,t)*ss(1.02,.86,t)); w=w*W/max(w.max(),1e-6)
        if rim=='teeth': f=np.abs(((t*30+np.sign(u)*.2)%1)); g=np.abs(((t*9)%1)); w=w*(1-.075*f**1.4-.05*g)
        if rim=='fine': w=w*(1-.045*((t*44)%1))
        if rim=='wave': w=w*(1-.022*(1+np.cos(t*nv*2*np.pi*1.05)))
        a=np.abs(u); dist=(w-a); wid={'oak':.31,'birch':.40,'hazel':.42,'willow':.10,'cherry':.27,'beech':.31}[kind]; px=S/2; A=np.clip(dist*px/1.5+.5,0,1)*(v>v0); stem=(a<.020/max(wid,.12)*.36)*(v<=v0+.02); A=np.maximum(A,stem*(v>.004)); edge=np.exp(-np.clip(dist,0,1)/.055)
        mid=np.exp(-(a/(.017*(1.35-t)*.36/wid))**2); r=(t-sl*wid*a*1.05-cu*a*a)*nv+.35; dd=np.abs(r-np.round(r))/nv; reach=ss(.0,.16,dist)
        sec=np.exp(-(dd/(.0048*(1.3-.6*a)))**2)*reach*(t>.02); lad=np.sin((a*wid*46+.8*fbm(u*3,v*5,3,sd+5))*2*np.pi)*.5+.5; lad=np.exp(-((1-lad)/.10)**2)*.6; ve=mid; bul=-np.cos(r*2*np.pi)*.5
        net=np.maximum(net*.8,lad*(kind!='willow')); 
    n1=np.clip(ve*.95+sec*.62,0,1); n2=net*(1-n1)
    c=base*(1+.16*big[...,None]+.09*fine[...,None])*(1+.07*bul[...,None]); lite=np.minimum(base*1.42+[.075,.065,.045],1); c=c+(lite-c)*(n1*.80+n2*.10+net2*.035)[...,None]; c=c*(1-.13*edge[...,None]*np.array([.4,1,1.]))
    r=np.random.default_rng(sd); sp=np.zeros((S,S))
    for k in range(26): cy,cx=r.random(2)*S; rr=r.uniform(1.5,6.5)*S/1024; yy=slice(max(0,int(cy-20)),int(cy+20)); xx=slice(max(0,int(cx-20)),int(cx+20)); Y,X=np.mgrid[yy,xx][:, :S,:S]; Y=np.clip(Y,0,S-1);X=np.clip(X,0,S-1); sp[Y,X]=np.maximum(sp[Y,X],r.uniform(.25,.75)*np.exp(-(((Y-cy)**2+(X-cx)**2)/rr**2)**1.5))
    c=c*(1-sp[...,None])+np.array([.34,.24,.10])*sp[...,None]
    H=bul*.55-ve*1.0-sec*.62-n2*.16+fine*.10; return c,A,H
def relief(H,k,S): gy,gx=np.gradient(gaussian_filter(H,1.0)); return -gx*k*S/1024*1.0,-gy*k*S/1024*1.0
def flower(S=1024):
    y,x=np.meshgrid((np.arange(S)+.5)/S*2-1,(np.arange(S)+.5)/S*2-1,indexing='ij'); r=np.hypot(x,y); a=np.arctan2(x,y); c=np.zeros((S,S,3)); A=np.zeros((S,S)); H=np.zeros((S,S)); top=np.full((S,S),-9.)
    for k in range(5):
        for lay in range(1): 
            b=(a-k*2*np.pi/5+np.pi)%(2*np.pi)-np.pi; t=np.clip(r/.98,0,1.2); w=.74*np.sin(np.clip(t,0,1)**.92*np.pi*.94)**.55*np.clip(t*3.2,0,1)**.35; no=.07*np.exp(-(b*r/.05)**2); d=np.minimum(w*.72-np.abs(b)*np.maximum(r,.02)*1.05,(.96-no-t)); m=np.clip(d*S*.5+.5,0,1); z=-np.abs(b)*.9+k*.12-.3*(k==4)*(b<0); st=fbm(b*9+k,r*2,3,k+4)*.5+np.sin(b*46+2*r)*.25*np.clip(1-r,0,1)
            q=np.stack([.985-.035*np.exp(-r*3),.845+.10*r-.20*np.exp(-r*6),.895+.05*r-.13*np.exp(-r*6)],-1)*(1-.035*st[...,None])*(1-.10*np.exp(-np.clip(d,0,1)/.02))[...,None]; use=(m>.5)&(z>top); c[use]=q[use]; top=np.where(use,z,top); A=np.maximum(A,m); H=np.where(use,-np.abs(b)*.8+st*.10+.25*r,H)
    g=np.random.default_rng(3); out=lambda cx,cy,rr,col,hh:(lambda q:(c.__setitem__(q,col),H.__setitem__(q,hh+0*H[q]),A.__setitem__(q,1.)))((x-cx)**2+(y-cy)**2<rr*rr)
    for k in range(22):
        b=g.uniform(0,6.28);L=g.uniform(.20,.46);n=60
        for j in range(n): q=j/n*L; out(np.cos(b)*q,np.sin(b)*q,.007,(.97,.86,.88),.55)
        out(np.cos(b)*L,np.sin(b)*L,.026,np.array((.88,.66,.22))*g.uniform(.8,1.1),1.0)
    out(0,0,.055,(.62,.70,.30),1.1); return c,A,H*2
def needles(kind,S=1024):
    """a shoot seen from the side: x across, y along; the tip is at y=1"""
    r=np.random.default_rng(9 if kind=='spray' else 10); c=np.zeros((S,S,3)); A=np.zeros((S,S)); H=np.zeros((S,S)); N=np.zeros((S,S,2)); z=np.full((S,S),-9.)
    wx,wy=(.055,.30) if kind=='spray' else (.30,.36); y,x=np.mgrid[0:S,0:S]
    def ln(p,q,w,col,zz,tap):
        """a needle from p to q (metres), width w"""
        P=np.array([(p[0]/wx+.5)*S,p[1]/wy*S]);Q=np.array([(q[0]/wx+.5)*S,q[1]/wy*S]); kx,ky=S/wx,S/wy; m=int(w*max(kx,ky)+3); x0,x1=int(max(0,min(P[0],Q[0])-m)),int(min(S,max(P[0],Q[0])+m)); y0,y1=int(max(0,min(P[1],Q[1])-m)),int(min(S,max(P[1],Q[1])+m))
        if x1<=x0 or y1<=y0: return
        X=(x[y0:y1,x0:x1]+.5)/kx-wx/2;Y=(y[y0:y1,x0:x1]+.5)/ky; d=np.array(q,float)-p; L=np.hypot(*d); d/=L; t=(X-p[0])*d[0]+(Y-p[1])*d[1]; s=(X-p[0])*d[1]-(Y-p[1])*d[0]; tt=np.clip(t/L,0,1); ww=w*.5*(1-tt**4*.75 if tap else np.ones_like(tt)); g=(np.abs(s)<ww)&(t>0)&(t<L)&(zz+.1*tt>z[y0:y1,x0:x1])
        sw=(s/ww)[g]; sh=1-.30*np.abs(sw)+.16*(np.abs(sw)<.22); cc=np.asarray(col)[None]*sh[:,None]*(.72+.40*tt[g])[:,None]; c[y0:y1,x0:x1][g]=cc; A[y0:y1,x0:x1][g]=1; z[y0:y1,x0:x1][g]=(zz+.1*tt)[g]; N[y0:y1,x0:x1][g]=np.stack([sw*d[1]*.9,-sw*d[0]*.9],-1)
    ln((0,0),(0,wy*.985),.0034 if kind=='spray' else .0042,(.40,.30,.19),0,False)
    if kind=='spray':
        for j in range(480):
            t=r.uniform(.0,1)**.9; tip=ss(.80,1,t); sd=r.choice([-1,1]); a=sd*r.uniform(.30,1.05)*(1-.62*tip)+r.normal(0,.08); L=r.uniform(.014,.021)*(1-.25*tip); p=(sd*.0012,t*wy*.965); g=np.array([.135,.255,.115])*(1+r.normal(0,.18))+tip*np.array([.10,.15,.02]); ln(p,(p[0]+np.sin(a)*L,min(p[1]+np.cos(a)*L,wy*.998)),.0019,np.clip(g,0,1),r.uniform(-1,1),True)
    else:
        for j in range(560):
            t=r.uniform(.05,1)**.8; sd=r.choice([-1,1]); a=sd*r.uniform(.12,.85)*(1-.35*t); L=r.uniform(.075,.125); L=min(L,(wy*.995-t*wy*.80)/max(np.cos(a),.2)); p=(sd*.0015,t*wy*.80); g=np.array([.195,.315,.145])*(1+r.normal(0,.17)); b=a+sd*.15; m_=(p[0]+np.sin(a)*L*.5,p[1]+np.cos(a)*L*.5); zz=r.uniform(-1,1); ln(p,m_,.0024,np.clip(g,0,1),zz,False); ln(m_,(m_[0]+np.sin(b)*L*.5,m_[1]+np.cos(b)*L*.5),.0023,np.clip(g*1.1,0,1),zz,True)
    return c,A,N
def pinna(S=1024):
    """one side leaflet of a fern frond, with its own lobes; tip at y=1"""
    y,x=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S*2-1,indexing='ij'); n=15; c=np.zeros((S,S,3)); A=np.zeros((S,S)); H=np.zeros((S,S)); big=fbm(x*3,y*9,4,3); fine=fbm(x*30,y*60,3,8); tp=-9*np.ones((S,S))
    for k in range(n*2):
        sd=1 if k%2 else -1; t=(k//2+.55)/(n+.6)+(.012 if sd>0 else 0); L=.93*(1-t)**.62*(.80+.20*min(1,t*6)); ang=.30+.12*t; dx,dy=np.cos(ang),np.sin(ang)*.30; q=(x*sd*dx/1.+(y-t)*dy*9.); q=x*sd/L; yy=(y-t-.115*L*q*(1+.25*q))/.0385; w=np.clip(1-np.clip(q,0,1)**2.6,0,1)**.62*(1.0-.12*np.clip(q,0,1)); w=w*(1-.13*np.abs(((q*7+.3)%1)-.5)*2*(q>.12)); d=w-np.abs(yy); m=np.clip(d*.0385*S*.75+.5,0,1)*(q>-.05)*(q<1)
        v2=np.exp(-(yy/.075)**2); sv=np.abs(((q*8-np.abs(yy)*.9)%1)-.5); s2=np.exp(-((.5-sv)/.07)**2)*(np.abs(yy)>.05); z=-np.abs(yy)*.3-k*.001; use=(m>.4)&(z>tp); g=np.array([.245,.415,.115])*(1+.13*big[use]+.07*fine[use])[:,None]*(1.10-.22*np.clip(1-q[use],0,1))[:,None]; li=np.minimum(g*1.38+.05,1); g=g+(li-g)*(np.clip(v2*.8+s2*.32,0,1)[use])[:,None]; c[use]=g; A=np.maximum(A,m); H[use]=(np.sqrt(np.clip(1-yy**2,0,1))*.9-v2*.8-s2*.3)[use]; tp=np.where(use,z,tp)
    s=np.abs(x)<.045*(1.1-y); c[s]=np.array([.37,.45,.17]); A=np.maximum(A,s*(y<.985)); H[s]=1.2; return c,A,H*1.6
def twig(S=1024):
    y,x=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S,indexing='ij'); wrap=lambda f:f; n=fbm(x*6,y*9,5,2); f=fbm(x*30,y*12,4,6); r=np.random.default_rng(5); c=np.array([.36,.285,.205])*(1+.26*n+.18*f)[...,None]; H=n*.8+f*.8
    for k in range(70): cy,cx=r.random(2); a=np.exp(-(((y-cy)/.006)**2+((x-cx)/.030)**2)**1.5); c=c*(1-a[...,None]*.8)+np.array([.60,.54,.43])*a[...,None]*.8; H+=a*1.6
    return np.clip(c,0,1),np.ones((S,S)),H
def pad(S=1024):
    """a water lily leaf from above: forked ribs from the notch outwards, a reddish rim. Neutral: the plant gives the green"""
    y,x=np.meshgrid((np.arange(S)+.5)/S*2-1,(np.arange(S)+.5)/S*2-1,indexing='ij'); r=np.hypot(x,y); a=np.arctan2(x,y); w=.975+.010*np.sin(a*7)+.007*np.sin(a*17+1); d=np.minimum(w-r,(np.abs(a)-.13)*np.maximum(r,.02)+.0*r); A=np.clip(d*S*.5/1.4+.5,0,1); q=np.zeros((S,S)); n=11
    for k in range(3): m=n*2**k; b=(a/(2*np.pi)+.5)*m; dd=np.abs(b-np.round(b))*2*np.pi/m*r; q=np.maximum(q,np.exp(-(dd/(.013-.003*k)/(1.25-r*.8))**2)*ss(.30*k-.12,.30*k+.06,r)*(1-.25*k))
    net=areoles(S,70,3); big=fbm(x*3,y*3,4,5); f=fbm(x*24,y*24,4,6); c=np.array([.80,.80,.76])*(1+.10*big+.05*f)[...,None]; c=c+(np.array([.96,.94,.80])-c)*(q*.55+net*(1-q)*.07)[...,None]; e=np.exp(-np.clip(d,0,1)/.022); c=c*(1-e[...,None]*.55)+np.array([.92,.50,.42])*e[...,None]*.5
    return np.clip(c,0,1),A,-q*1.2-net*.12+f*.12
def petal(S=1024):
    """any petal: fine veins that fan out, crumpled like tissue; the flower gives the colour"""
    v,u=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S*2-1,indexing='ij'); no=fbm(u*2.5+3,v*0+1,3,4)*.030+fbm(u*9,v*0,3,8)*.012; d=np.minimum(.985-.13*u*u+no-v,(.985-np.clip(v-.62,0,1)**2*1.5-np.abs(u))*.6); A=np.clip(d*S/1.4+.5,0,1); s=u/(.45+.55*v); fan=.5+.5*np.sin(s*44+1.3*fbm(u*2,v*3,3,2)*3); fan2=.5+.5*np.sin(s*101+fbm(u*4,v*5,3,7)*4); cr=fbm(u*5,v*2.2,4,11); big=fbm(u*2,v*2,3,12)
    k=.80+.085*(fan-.5)+.05*(fan2-.5)+.07*cr+.04*big+.06*(v-.5); c=np.repeat(k[...,None],3,-1); c*=1-.10*np.exp(-np.clip(d,0,1)/.02)[...,None]; return np.clip(c,0,1),A,fan*.5+fan2*.25+cr*2.6
def grassblade(S=1024):
    v,u=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S*2-1,indexing='ij'); m=np.exp(-(u/.07)**2); p=.5+.5*np.cos(u*2*np.pi*9); big=fbm(u*2,v*5,4,21); f=fbm(u*20,v*60,4,22); c=np.array([.80,.80,.78])*(1+.09*big+.06*f+.07*(p-.5))[...,None]; c=c+(np.array([.93,.93,.84])-c)*(m*.6)[...,None]; c*=(.90+.14*v)[...,None]; return np.clip(c,0,1),np.ones((S,S)),p*.8-m*1.4+f*.15
def make(kind,S=1024):
    if kind in('spray','tuft'): c,A,N=needles(kind,S); nx,ny=N[...,0],N[...,1]
    else: c,A,H=(pinna(S) if kind=='pinna' else flower(S) if kind=='flower' else twig(S) if kind=='twig' else pad(S) if kind=='pad' else petal(S) if kind=='petal' else grassblade(S) if kind=='blade' else blade(kind,S)); nx,ny=relief(H,{'twig':5.,'flower':7.,'pinna':7.,'petal':6.}.get(kind,9.),S)
    from raster import dilate
    if kind not in('flower','twig','pad','petal','blade'): c=c*[1.07,.985,1.06] if kind not in('spray','tuft') else c*[1.10,.98,1.0]
    f=lambda q:q.reshape(S//2,2,S//2,2,*q.shape[2:]).mean((1,3)); a=f(A); w=np.maximum(a,1e-6); col=f(c*A[...,None])/w[...,None]; n=np.dstack([f(nx*A)/w,f(ny*A)/w]); l=np.maximum(1,np.linalg.norm(n,axis=-1,keepdims=True)/.92); n=n/l; col=dilate(col,a); n=dilate(np.dstack([n,0*a]),a)[...,:2]; return np.clip(col,0,1).astype('f4'),np.dstack([n*.5+.5,a]).astype('f4')
if __name__=='__main__':
    import multiprocessing as mp
    from PIL import Image
    with mp.get_context('fork').Pool(4) as p: R=p.map(make,LAYERS,chunksize=1)
    A=np.stack([r[0] for r in R]); N=np.stack([r[1] for r in R]); np.savez_compressed('build/leaves.npz',A=A,N=N)
    k=[np.dstack([a*n[...,2:]+(1-n[...,2:])*.93]) for a,n in zip(A,N)]; Image.fromarray(((np.concatenate([np.concatenate(k[i:i+4],1) for i in(0,4,8,12)]) if len(k)%4==0 else np.concatenate([np.concatenate((k+[k[0]*0+1]*(-len(k)%4))[i:i+4],1) for i in range(0,len(k),4)]))*255).astype('u1')).save('shots/leaves.png'); print([round(float(n[...,2].mean()),2) for n in N])
