"""The rock wall the brook falls over: beds of stone broken into blocks, ledges that catch moss, a slot worn back behind the water."""
import numpy as np
from build import *; from noise import fbm, ss
from layout import *
NRM=np.array([.42,-.907]); TAN=np.array([.907,.42])
def cells(x,y,seed):
    """jittered blocks in unit cells: distance to the joint, id, and place inside the block"""
    ix=np.floor(x).astype(int); iy=np.floor(y).astype(int); H=lambda a,b,k:np.modf(np.abs(np.sin(a*127.1+b*311.7+k*74.7+seed)*43758.5453))[0]
    b1=np.full(x.shape,9.);b2=b1.copy();I=np.zeros(x.shape+(2,));D=np.zeros(x.shape+(2,))
    for j in(-1,0,1):
        for i in(-1,0,1):
            cx=ix+i;cy=iy+j; px=cx+.5+.36*(H(cx,cy,1)*2-1);py=cy+.5+.30*(H(cx,cy,2)*2-1); dx=x-px;dy=y-py; d=np.maximum(np.abs(dx),np.abs(dy))*.75+.25*np.hypot(dx,dy); m=d<b1; b2=np.where(m,b1,np.minimum(b2,d)); b1=np.where(m,d,b1); I[m]=np.stack([cx,cy],-1)[m]; D[m]=np.stack([dx,dy],-1)[m]
    return b2-b1,H(I[...,0],I[...,1],5),H(I[...,0],I[...,1],6),H(I[...,0],I[...,1],7),D
def wall(t,y,lip,foot):
    """how far the face stands out from the buried ground, metres"""
    q=t+.55*fbm(t/5,y/5,2,11); w=y+.35*fbm(t/7,y/9,2,12)+.10*t
    e,a,b,c,D=cells(q/2.7,w/1.45,3.1); big=.15+.85*a+(b-.5)*D[...,0]*.8+(c-.35)*D[...,1]*-.7; big-=.26*ss(.10,.0,e)
    e2,a2,b2,c2,D2=cells(q/1.05+3.3,w/.62+1.7,8.4); med=.20*a2+(b2-.5)*D2[...,0]*.26-.09*ss(.13,0,e2)
    bed=.38*(np.modf((w/3.3+.2*np.sin(t/6)+40))[0]) # each bed leans out until the next one starts
    r=big+med*(.35+.65*ss(.05,.25,e))+bed+.07*fbm(t/1.3,y/1.3,4,14); u=np.clip((y-foot)/max(lip-foot,1),0,1.4); r+=.55*ss(.22,0,u)-.35*ss(.75,1.0,u)
    slot=ss(2.5,1.35,np.abs(t-.35)); ledge=lambda t0,y0,o,s:o*np.exp(-((t-t0)/s)**2)*ss(y0+.35,y0-.05,y)*ss(y0-1.7,y0-.5,y)
    r=r*(1-slot)+slot*(.10+.30*med+.10*fbm(t/.9,y/.9,3,15)); r=np.maximum(r,0)+ledge(-.9,foot+8.9,1.05,.9)+ledge(1.0,foot+4.7,1.35,1.0); return r
def cliff(Y,t0,t1,step,topY,poolY,seed):
    """one stretch, in its own frame: x along the wall, z out of it; returns part, origin"""
    from cabin import PLAIN
    line=lambda t:np.array(FALL)+TAN*np.asarray(t)[...,None]
    def ground(t,o): p=line(t)-NRM*np.asarray(o)[...,None]; return Y(p[...,0],p[...,1])
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d, minimum_filter1d
    OF=np.linspace(-7,8,151); dO=OF[1]-OF[0]; tt=np.linspace(t0-4,t1+4,int((t1-t0+8)/.1)+1); A_,B_=np.meshgrid(tt,OF,indexing='ij'); GG=np.minimum.accumulate(ground(A_,B_),1); rng_=np.arange(len(tt))
    LO,HI,OD=[],[],[]
    for g in GG:
        k=int(np.argmax(g[:-6]-g[6:])); top=g[max(k-10,0)]; m=max(k-10,0); 
        while m<len(g)-1 and g[m+1]>top-.55: m+=1
        LO.append(g[min(k+16,len(g)-1)]); HI.append(top); OD.append(OF[m])
    ON=gaussian_filter1d(minimum_filter1d(np.array(OD),11),4)-.40; OD=gaussian_filter1d(maximum_filter1d(np.array(OD),9),5); LO=gaussian_filter1d(np.array(LO),12); HS=gaussian_filter1d(np.array(HI),12); HI=gaussian_filter1d(np.array(HI),3) # OD: how far out the ground still stands at full height
    GS=gaussian_filter1d(GG,3,axis=0)
    def shape(ts,ny,nc):
        G=np.minimum.accumulate(ground(*np.meshgrid(ts,OF,indexing='ij')),1); P=np.zeros((len(ts),ny+nc,3)); lo_=np.interp(ts,tt,LO)-1.1; hi_=np.interp(ts,tt,HI); hs_=np.interp(ts,tt,HS); od_=np.interp(ts,tt,OD)
        for i,t in enumerate(ts):
            g=G[i]; lo,hi,od=lo_[i],hi_[i],od_[i]; h_=hs_[i]-lo; sl=ss(2.6,1.3,abs(t-.35)); full=np.clip((h_-2.5)/6,.0,1)
            y=np.linspace(lo,hi+.02,ny); o=gaussian_filter1d(np.interp(-y,-g,OF),1.2); r=wall(np.full(ny,t),y,hs_[i],max(lo+.9,poolY)); r=r*full+.16*np.clip((h_-2.2)/2,-1.5,1); z=o+r
            need=od+(.34+.16*float(fbm(np.array([t/.8]),np.array([5.37]),2,16)[0]))*np.clip((h_-1.)/2,0,1); w=ss(hi-1.7,hi-.25,y); z=np.maximum(z,z*(1-w)+np.maximum(z,need)*w) # the crown reaches past the last of the soil
            # crown: over the edge and back into the ground
            k0=int(np.clip(round((t-tt[0])/.1),0,len(tt)-1)); b=np.arange(1,nc+1)/nc; zb=min(od-1.75,ON[k0]-1.0)-.5*float(fbm(np.array([t/2.2]),np.array([2.11]),2,17)[0]); zf=z[-1]; zz=zf+(zb-zf)*b; k=int(np.clip(round((t-tt[0])/.1),0,len(tt)-1)); gy=np.interp(np.minimum(zz,ON[k]),OF,GS[k]); q1=cells(np.full(nc,t/1.5),zz/1.1,12.4); lump=(.16*q1[1]-.10*ss(.12,0,q1[0]))*(1-sl)+.03*sl; yy=gy+(.045+lump*full)*(1-b**3)-.30*b**4; yy[:2]-=np.array([.05,.01])[:len(yy[:2])]
            P[i]=np.c_[np.full(ny+nc,t),np.r_[y-.0,yy],np.r_[z,zz]]; P[i,ny-1,1]=min(P[i,ny-1,1],yy[0]-.07); P[i,ny-2,1]=min(P[i,ny-2,1],yy[0]-.2)
        return P
    M=Part(seed)
    def surf(P,uvk=.52,px=False):
        nt,ny=P.shape[:2]; du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; F=[]
        for i in range(nt-1):
            for j in range(ny-1): a=i*ny+j; q=((a,a+ny,a+ny+1),(a,a+ny+1,a+1)) if (i+j)&1 else ((a,a+ny,a+1),(a+ny,a+ny+1,a+1)); F+=q
        L=np.cumsum(np.linalg.norm(np.diff(P,axis=1,prepend=P[:,:1]),axis=-1),1); W=np.cumsum(np.linalg.norm(np.diff(P[:,:,[0,2]],axis=0,prepend=P[:1,:,[0,2]]),axis=-1),0)*.35+P[...,0]*.65; return P.reshape(-1,3),N.reshape(-1,3),np.stack([W*uvk,L*uvk],-1).reshape(-1,2),np.array(F)
    def boxed(M_,V,N,F): # every triangle takes the texture from the side it faces, so ledges and the crown are not smeared
        g=np.abs(N[F].sum(1)); g[:,1]*=1.12; ax=np.argmax(g,1); W=V+c
        for a,(u,v) in enumerate(((2,1),(0,2),(0,1))):
            f=F[ax==a]
            if len(f)==0: continue
            ix,inv=np.unique(f.ravel(),return_inverse=True); wet=ss(2.3,1.7,np.abs(W[ix][:,:1]-.35)); M_.add(V[ix],N[ix],W[ix][:,[u,v]]*.52+a*.37,inv.reshape(-1,3),ROCK,np.array([1.0,.985,.95])*(1-.52*wet))
    n=int(round((t1-t0)/step)); ny=int(round(16.5/step)); nc=int(round(2.6/step)); P=shape(np.linspace(t0,t1,n+1),ny,nc); c=np.array([(t0+t1)/2,0,0]); V,N,U,F=surf(P-c); boxed(M,V,N,F); 
    Q=shape(np.linspace(t0,t1,max(3,int((t1-t0)/1.15)+1)),12,3); Q[:,:,2]-=.16; Q[:,12:,1]-=.22; V,N,_,F=surf(Q-c); M.proxy(V,F,ROCK,(1.0,.985,.95)); M2=Part(seed+1); P=shape(np.linspace(t0,t1,n//3+1),ny//3,max(4,nc//3)); V,N,U,F=surf(P-c); boxed(M2,V,N,F); o=line(c[0]); return [M,M2],(float(o[0]),0.,float(o[1])),float(np.arctan2(-TAN[1],TAN[0]))
