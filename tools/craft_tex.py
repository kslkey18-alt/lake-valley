"""Worked surfaces: sawn planks, peeled logs, planed boards, split shakes, hewn stone; and the finer stuff of small things: cloth, wool, iron, glaze, leather, paper, rope, paint, mortar. All height fields, all tileable; v runs along the grain."""
import numpy as np, sys, os
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from noise import *
def grid(n): a=(np.arange(n)+.5)/n; v,u=np.meshgrid(a,a,indexing='ij'); return u,v
def nz(u,v,fu,fv,o,s,g=.5):
    """periodic noise with separate periods across and along"""
    r=np.zeros_like(u);a=1.;t=0.
    for k in range(o):
        n=u.shape[0]; rg=np.random.default_rng(s*31+k); q=rg.normal(size=(int(fv*2**k),int(fu*2**k))); 
        # periodic cubic-ish interpolation through a wrapped spline of random values
        from scipy.ndimage import zoom, map_coordinates
        r+=a*map_coordinates(q,[(v*q.shape[0])-.5,(u*q.shape[1])-.5],order=2,mode='grid-wrap'); t+=a*a; a*=g
        if fu*2**(k+1)>n/2 or fv*2**(k+1)>n/2: break
    return r/np.sqrt(t)
def fibre(n,s,L,W):
    q=gaussian_filter(np.random.default_rng(s).normal(size=(n,n)),(L*n/1024,W*n/1024),mode='wrap'); return q/q.std()
def hn(h,scale,n): # h in fractions of the tile
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*n/2*scale; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*n/2*scale; N=np.stack([-gx,-gy,np.ones_like(h)],-1); return N/np.linalg.norm(N,axis=-1,keepdims=True)
def cav(h,n,amt,sig=(2,6,16)):
    a=np.zeros_like(h)
    for s in sig: q=s*n/1024*2; a+=np.clip((gaussian_filter(h,q,mode='wrap')-h)/q*n,0,3)
    return np.exp(-a*amt)
C=lambda *c:np.array(c,float)
def mixc(a,b,k): k=np.clip(k,0,1)[...,None]; return a*(1-k)+b*k
def out(a,h,n,scale=1.,ao=.25):
    N=hn(h,scale,n); q=h-np.percentile(h,.5); q=np.clip(q/max(np.percentile(q,99.5),1e-9),0,1); a=np.clip(a*(cav(h,n,ao)[...,None]*.85+.15),0,1); return a.astype('f4'),np.dstack([N[...,0]*.5+.5,-N[...,1]*.5+.5,q]).astype('f4')
def grain(u,v,K,amp,s,fu=2,fv=1):
    """year rings met by a flat cut: long nested arches. returns ring phase 0..1 and ring number"""
    w=nz(u,v,fu,fv,2,s,.38)*amp+.16*nz(u,v,7,2,2,s+1); R=K*u+w; return R-np.floor(R),np.floor(R)
def knots(u,v,n,s,r0=.018,r1=.034,el=1.35):
    """each knot: distance field, bends the grain around it"""
    rg=np.random.default_rng(s); d=np.full(u.shape,9.); bend=np.zeros_like(u)
    for _ in range(n):
        cx,cy=rg.random(2); r=rg.uniform(r0,r1); du=((u-cx+.5)%1-.5)/r; dv=((v-cy+.5)%1-.5)/(r*el); q=np.hypot(du,dv); d=np.minimum(d,q); bend+=np.sign(du)*np.exp(-(du/2.6)**2-(dv/4.2)**2)*r*1.6
    return d,bend
def checks(n,s,cnt,Lr,wr):
    """drying cracks along the grain"""
    rg=np.random.default_rng(s); u,v=grid(n); m=np.zeros((n,n))
    for _ in range(cnt):
        cx,cy=rg.random(2); L=rg.uniform(*Lr); w=rg.uniform(*wr); ph=rg.uniform(0,6); dv=(v-cy+.5)%1-.5; k=np.abs(dv)<L; du=((u-cx-.0022*np.sin(dv*22+ph)-.0009*np.sin(dv*61+ph*2)+.5)%1-.5); ww=w*(1-(dv/L)**2).clip(0)**.8*(1+.16*np.sin(dv*90+ph)); m=np.maximum(m,np.where(k,np.clip(1.3-np.abs(du)/np.maximum(ww,1e-5),0,1),0))
    return m
def timber(n,s,K,amp,light,dark,kn,ck,relief,pores=.0,sheen=.0,ring=.62):
    u,v=grid(n); kd,bend=knots(u,v,kn,s+5); f,i=grain((u-bend)%1,v,K,amp,s); late=ss(.45,.93,f)*ss(1.,.965,f); rg=np.random.default_rng(s+9); tone=rg.normal(0,1,64)[(i.astype(int)%64)]*.06; f1=fibre(n,s+2,60,.8); f2=fibre(n,s+3,26,.55); f3=fibre(n,s+4,120,5.)
    a=mixc(light,dark,late*ring+.06*f1+.05*f3+tone+.10); a=a*(1+.055*f2+.045*f1)[...,None]; h=.0011*(1-late)*relief+.00042*f2*relief+.0005*f1*relief+.0008*f3*relief
    if pores>0: p=ss(1.5,2.5,fibre(n,s+6,11,.5)); a*=(1-.42*pores*p[...,None]); h-=.0012*p*pores
    k=ss(1.15,.75,kd); kr=.5+.5*np.sin(kd*17); kc=mixc(C(.30,.17,.09),C(.17,.09,.05),kr*.6); a=a*(1-k[...,None])+kc*k[...,None]*(light.mean()/.42); halo=np.exp(-((kd-1.15)/.35)**2); a*=(1-.32*halo[...,None]); h+=.0012*k-.0014*np.exp(-((kd-1.05)/.10)**2)
    return u,v,a,h
def plank(n=1024): # floor: planed pine, walked smooth, pale where feet go
    u,v,a,h=timber(n,11,15,3.4,C(.68,.545,.40),C(.48,.335,.215),3,0,.7,.35,ring=.48); w=nz(u,v,2,3,3,40); a=mixc(a,a*1.10+.02,ss(.2,1.2,w)*.7); sc=np.zeros_like(u); rg=np.random.default_rng(3)
    for _ in range(26): # scuffs and dents
        cx,cy=rg.random(2);an=rg.uniform(0,3.14);L=rg.uniform(.02,.10);du=(u-cx+.5)%1-.5;dv=(v-cy+.5)%1-.5;p=du*np.cos(an)+dv*np.sin(an);q=-du*np.sin(an)+dv*np.cos(an); sc=np.maximum(sc,np.exp(-(q/.0011)**2)*(np.abs(p)<L))
    a*=(1-.13*sc[...,None]); h-=.0005*sc; ck=checks(n,21,9,(.04,.16),(.0006,.0016)); a*=(1-.75*ck[...,None]); h-=.004*ck; return out(a,h,n,1.0,.22)
def log(n=1024): # peeled trunk: long wavy fibre, drying cracks, the odd knot, flats left by the drawknife
    u,v,a,h=timber(n,31,11,2.8,C(.66,.52,.375),C(.50,.365,.24),4,0,1.0,0.,ring=.34); fl=nz(u,v,5,2,2,33); fa=ss(-.2,.9,fl); a*=(1+.09*fl)[...,None]; h+=.0032*fl; ck=np.maximum(checks(n,32,7,(.18,.42),(.0022,.0052)),checks(n,34,34,(.03,.13),(.0006,.0016))); a=a*(1-.86*ck[...,None])+C(.07,.045,.03)*ck[...,None]*.5; h-=.016*ck; g=nz(u,v,3,3,4,36); a=mixc(a,a*C(.78,.74,.70),ss(.5,1.7,g)*.6); return out(a,h,n,1.0,.22)
def beam(n=1024): # rough sawn, out in the weather: silvering, raised grain, blade marks
    u,v,a,h=timber(n,51,13,3.0,C(.56,.455,.35),C(.37,.265,.18),3,0,1.7,0.); saw=np.sin((v*88+1.2*nz(u,v,2,4,2,53)+u*3)*6.283)*(.5+.5*nz(u,v,3,3,2,54)).clip(0,1.4); h+=.00022*saw; a*=(1+.014*saw)[...,None]; gr=ss(-.3,1.4,nz(u,v,3,4,4,55)); a=mixc(a,C(.47,.455,.425)*(a.mean(-1,keepdims=True)/.40),gr*.55); ck=np.maximum(checks(n,56,9,(.10,.34),(.0014,.0036)),checks(n,57,46,(.02,.10),(.0005,.0013))); a*=(1-.80*ck[...,None]); h-=.010*ck; return out(a,h,n,1.0,.24)
def board(n=1024): # furniture: planed hardwood, oiled
    u,v,a,h=timber(n,71,19,4.4,C(.57,.41,.28),C(.36,.23,.145),1,0,.35,1.,ring=.52); a*=(1+.05*nz(u,v,2,2,3,73))[...,None]; return out(a,h,n,1.0,.16)
def shake(n=1024): # split, never sawn: ridges run the whole length
    u,v=grid(n); r=.55*fibre(n,91,200,7)+.7*fibre(n,92,90,2.6)+.5*fibre(n,93,45,1.0)+.35*fibre(n,94,20,.6); f,i=grain(u,v,16,1.6,95); late=ss(.4,.9,f)*ss(1.,.95,f); a=mixc(C(.50,.44,.375),C(.30,.245,.20),.42-.20*r+.35*late); a=mixc(a,C(.50,.50,.485),ss(-.2,1.6,nz(u,v,3,2,4,96))*.65); ck=checks(n,97,26,(.05,.4),(.0008,.0030)); a*=(1-.78*ck[...,None]); h=.0042*r-.0012*late-.012*ck; li=ss(1.25,1.9,nz(u,v,9,9,4,98)); a=mixc(a,C(.44,.47,.33),li*.6); h+=.0012*li; return out(a,h,n,1.0,.26)
def stone(n=1024): # one hewn face of a grey sandstone: pick marks, pits, veins of warmer grain
    u,v=grid(n); b=nz(u,v,3,3,6,111,.52); f=nz(u,v,24,24,5,112,.62); g=np.random.default_rng(113).normal(size=(n,n)); g=gaussian_filter(g,.8,mode='wrap'); g/=g.std(); rg=np.random.default_rng(114); pk=np.zeros_like(u)
    for _ in range(420):
        cx,cy=rg.random(2);an=rg.normal(.9,.35);L=rg.uniform(.012,.040);w=rg.uniform(.002,.0045);x0,x1=int((cx-L)*n)-3,int((cx+L)*n)+4;y0,y1=int((cy-L)*n)-3,int((cy+L)*n)+4;X=np.arange(x0,x1);Y=np.arange(y0,y1);du=(X+.5)/n-cx;dv=((Y+.5)/n-cy)[:,None];p=du*np.cos(an)+dv*np.sin(an);q=-du*np.sin(an)+dv*np.cos(an);m=np.exp(-(q/w)**2)*np.clip(1-(p/L)**2,0,1)*rg.uniform(.4,1);ix=np.ix_(Y%n,X%n);pk[ix]=np.maximum(pk[ix],m)
    wu=u+.006*nz(u,v,20,20,3,119);wv=v+.006*nz(u,v,20,20,3,120); d,_,i_=worley(wu*40,wv*40,115,40); pit=ss(.34*i_**2,.05*i_,d)*ss(.5,1.6,nz(u,v,6,6,3,116))*(i_>.45); h=.011*b+.0024*f+.00035*g-.0040*pk-.0050*pit; warm=ss(-.6,1.3,nz(u,v,2,3,5,117)); a=mixc(C(.47,.455,.43),C(.575,.52,.435),warm); a=mixc(a,C(.385,.385,.39),ss(.4,1.6,nz(u,v,4,4,4,118))*.6); a*=(1+.10*f+.055*g+.05*b)[...,None]; a=a*(1-.30*pit[...,None])*(1+.07*pk[...,None]); return out(a,h,n,1.0,.20)
# ---- half-size sheets for small things; colour comes from the model, so these stay near white
def linen(n=512):
    u,v=grid(n); k=44; w=nz(u,v,6,6,3,131)*.05; x=(u+w*.05)*k;y=(v+w*.05)*k; cx=np.floor(x);cy=np.floor(y);o=((cx+cy)%2)<.5; fx=x-cx-.5;fy=y-cy-.5; rg=np.random.default_rng(132); tw=rg.normal(0,1,(2,k,k)); warp=np.sqrt(np.clip(1-(fx/.52)**2,0,1))*(.55+.45*np.cos(fy*3.1)); weft=np.sqrt(np.clip(1-(fy/.52)**2,0,1))*(.55+.45*np.cos(fx*3.1)); h=np.where(o,warp,weft); t=np.where(o,tw[0][cy.astype(int)%k,cx.astype(int)%k],tw[1][cy.astype(int)%k,cx.astype(int)%k]); str_=np.where(o,np.sin((fy*1.2+fx)*22),np.sin((fx*1.2+fy)*22)); a=(.80+.16*h+.030*t+.02*str_+.03*nz(u,v,4,4,3,133))[...,None]*C(1.0,.985,.955); return out(a,h*.0085+str_*.0004,n,1.0,.16)
def wool(n=512): # knitted: rows of leaning stitches, fuzzed
    u,v=grid(n); kx,ky=22,26; x=u*kx;y=v*ky; cx=np.floor(x);fx=x-cx-.5; s=np.sign(fx); yy=y+np.abs(fx)*1.15; cy=np.floor(yy);fy=yy-cy-.5; h=np.sqrt(np.clip(1-((np.abs(fx)-.25)/.27)**2,0,1))*np.sqrt(np.clip(1-(fy/.60)**2,0,1)); st=np.sin((fy*3+np.abs(fx)*9)*6.); fz=fibre(n,141,3,.7)*.5+fibre(n,142,.7,3)*.5; a=(.62+.34*h+.03*st*h+.045*fz)[...,None]*C(1,.99,.97); return out(a,.014*h+.0007*st*h+.0009*fz,n,1.0,.20)
def iron(n=512):
    u,v=grid(n); d,d2,i=worley(u*13,v*13,151,13); dm=ss(0,.9,d); f=nz(u,v,10,10,5,152,.6); r=ss(.7,1.8,nz(u,v,4,4,5,153)); a=mixc(C(.78,.79,.82),C(.95,.62,.42),r*.45)*(1+.07*f)[...,None]; return out(a,.0045*dm+.0013*f+.0010*r,n,1.0,.18)
def glaze(n=512): # fired clay under a glaze: specks and a soft drift of tone
    u,v=grid(n); d,_,i=worley(u*60,v*60,161,60); sp=ss(.26,.12,d)*(i>.72); a=(.90+.05*nz(u,v,3,3,4,162))[...,None]*C(1,.99,.97); a=a*(1-.62*sp[...,None]); h=.0016*nz(u,v,5,5,3,163)+.0004*nz(u,v,40,40,2,164); return out(a,h,n,1.0,.05)
def leather(n=512):
    u,v=grid(n); d,d2,i=worley(u*52,v*52,171,52); e=ss(0,.28,d2-d); w=nz(u,v,4,5,4,172); a=(.80+.12*e+.05*w+.05*(i-.5))[...,None]*C(1,.98,.95); wr=ss(1.1,2.2,nz(u,v,7,3,4,173)); a=mixc(a,a*1.22,wr*.6); return out(a,.0040*e+.0016*w,n,1.0,.14)
def pages(n=512): # the cut edge of a book block, leaves lying across v
    u,v=grid(n); q=np.random.default_rng(181).normal(size=n); q=gaussian_filter1d(q,.7,mode='wrap'); q/=q.std(); l=q[:,None]*np.ones((1,n)); l=l+.35*fibre(n,182,.6,40); s=nz(u,v,2,3,3,183); a=(.86+.055*l+.03*s)[...,None]*C(1.,.955,.84); return out(a,.0020*l,n,1.0,.18)
def rope(n=512):
    u,v=grid(n); x=(u*2+v*6); f=x-np.floor(x)-.5; h=np.sqrt(np.clip(1-(f/.52)**2,0,1)); st=np.sin((f*3.2+v*30-u*12)*6.283); fz=fibre(n,191,2,2); a=(.58+.36*h+.05*st+.05*fz)[...,None]*C(1.,.90,.70); return out(a,.030*h+.0020*st+.0010*fz,n,.8,.24)
def paint(n=512): # brushed paint on wood, worn along the edges of the grain
    u,v=grid(n); b=fibre(n,201,70,1.3)*.6+fibre(n,202,35,.7)*.4; g=ss(1.0,2.4,nz(u,v,7,3,5,203,.6)+.35*fibre(n,204,50,2)); a=(.93+.028*b+.03*nz(u,v,2,2,3,205))[...,None]*C(1,1,1); a=mixc(a,C(.62,.52,.42),g*.80); return out(a,.0013*b-.0030*g,n,1.0,.16)
def mortar(n=512):
    u,v=grid(n); rg=np.random.default_rng(211); g=gaussian_filter(rg.normal(size=(n,n)),.8,mode='wrap'); g/=g.std(); d,_,i=worley(u*38,v*38,212,38); peb=ss(.34,.18,d)*(i>.6); w=nz(u,v,4,4,6,213,.55); a=(.80+.06*g+.06*w)[...,None]*C(1.,.95,.86); a=mixc(a,(.62+.4*i)[...,None]*C(1.,.93,.82),peb*.7); return out(a,.0090*w+.0014*g+.0050*peb,n,1.0,.18)
def paper(n=512):
    u,v=grid(n); a=(.95+.015*nz(u,v,30,30,3,221)+.02*nz(u,v,3,3,4,222))[...,None]*C(1.,.97,.90); return out(a,.0009*nz(u,v,30,30,3,223),n,1.0,.05)
def feather(n=512):
    """small body feathers lying like tiles, tips towards +v: shaft, barbs, a paler rim. Neutral, the bird gives the colour"""
    u,v=grid(n); r=np.random.default_rng(40); C=np.zeros((n,n)); H=np.zeros((n,n)); K=9; R=11; z=np.full((n,n),-9.)
    for j in range(-2,R+1):
        for i in range(K+1):
            cx=(i+.5*(j%2))/K+r.normal(0,.05)/K if j<R-2 else None
            if cx is None: r0=np.random.default_rng(900+((j+R)%R)*50+i%K); cx=(i+.5*(j%2))/K
            q=np.random.default_rng(900+((j+R)%R)*50+(i+(0))%K); cx=(i%K+.5*(j%2))/K+q.normal(0,.06)/K; cy=(j+q.normal(0,.10))/R; du=((u-cx+.5)%1-.5)*K; dv=((v-cy+.5)%1-.5)*R; t=(dv+.2)/2.2; w=.72*np.sqrt(np.clip(1-((t-.50)/.52)**2,0,1)); a=np.abs(du); m=(t>0)&(t<1.02)&(a<w); zz=-((dv+.5)/R)-0*(j%R)*.001+.0001*i
            m&=(-dv>z*1+0) if False else (zz>z); e=np.clip((w-a)/.10,0,1)*np.clip((1.02-t)/.05,0,1); barb=.5+.5*np.sin((t*7-a*3.2)*2*np.pi*2.2); val=.72+.10*(barb-.5)+.16*np.exp(-(a/.035)**2)+.16*np.exp(-((1-e)*0+np.minimum((w-a)/.09,(1.02-t)/.09))**2)+q.normal(0,.045)-.22*np.clip(1-t*1.9,0,1)
            C[m]=val[m]; H[m]=(np.sqrt(np.clip(1-(a/.8)**2,0,1))*.5+t*.9+.10*barb)[m]; z[m]=zz[m]
    f=fbm(u*30,v*30,3,41,2.,.5,30); C=np.clip(C+.03*f,0,1); return out(np.repeat(C[...,None],3,-1)*np.array([1,.985,.96]),H*.0045,n)
BIG=['beam','stone','plank','log','board','shake']; SMALL=['linen','wool','iron','glaze','leather','pages','rope','paint','mortar','paper','feather']
if __name__=='__main__':
    from PIL import Image
    for k in sys.argv[1:]:
        a,b=globals()[k](); np.savez('build/g_%s.npz'%k,A=a,N=b); n=a.shape[0]; L=np.array([-.55,.5,.67]);L/=np.linalg.norm(L); nx=b[...,0]*2-1;ny=b[...,1]*2-1;nzz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1)); s=np.clip(nx*L[0]+ny*L[1]+nzz*L[2],0,1); Image.fromarray((np.clip(a**2.2*(s*1.5+.2)[...,None],0,1)**(1/2.2)*255).astype('u1')).save('shots/tx_%s.png'%k); print(k,a.mean((0,1)).round(3))
