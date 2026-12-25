"""Scatters trees, rocks and small plants over the valley."""
import numpy as np, pickle
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from layout import *; from noise import fbm, ss
D=dict(np.load('build/terrain.npz')); rng=np.random.default_rng(77)
def S(k,x,z,o=1): return map_coordinates(D[k] if isinstance(k,str) else k,[(np.asarray(z)+320)/640*1024-.5,(np.asarray(x)+320)/640*1024-.5],order=o,mode='nearest')
H=D['h']; HO=D['hO']
def Ho(x,z): return map_coordinates(HO,[(np.asarray(z)+OUT/2)/OUT*ON-.5,(np.asarray(x)+OUT/2)/OUT*ON-.5],order=1,mode='nearest')
KIND=['oak','maple','beech','birch','birch2','cherry','willow','spruce','spruce2','sapling','pine','bush','bush2']; K={k:i for i,k in enumerate(KIND)}
T=[] # kind,x,z,scale,yaw,rand
def put(k,x,z,s=1.,yaw=None): T.append((K[k],x,z,s,rng.uniform(0,6.283) if yaw is None else yaw,rng.random()))
# hand placed
put('oak',OAK[0],OAK[1],1.12,.6)
for x,z,s in ((116,4,1.0),(112,-22,1.05),(76,-22,.95),(74,26,1.1),(121,22,.95),(90,36,.9)): put('cherry',x,z,s)
for x,z,s in ((-146,44,1.05),(-137,82,.95),(-119,104,1.0),(66,-30,1.0),(-58,-60,.9),(56,58,.95),(-8,118,.85)): put('willow',x,z,s)
put('pine',-84,1,.62);put('birch2',-76,5,.75);put('bush',-88,4,.9);put('bush2',-80,-2,1)
for x,z in ((-214,-78),(-216,-40),(-186,-92)): put('pine',x,z,rng.uniform(.85,1.05))
for x,z,s in ((48,186,.9),(118,150,.95),(133,88,1.0),(36,128,.85)): put('maple',x,z,s)
hand=np.array([[t[1],t[2]] for t in T]); hr=np.array([7 if t[0]==0 else 4.2 for t in T])
allp=np.r_[D['loop'],D['spur'],D['jp'],D['cp']]
def free(x,z,rp,tall=True):
    m=(S('dp',x,z)>rp)&(S('ds',x,z)>3.6)&(S('dl',x,z)>2.5)&(S('slope',x,z)<.95)&(S('pd',x,z)>11)&(np.abs(S('cd',x,z)-1.5)*(np.abs(S('ct',x,z))<60)+99*(np.abs(S('ct',x,z))>=60)>4.0)
    m&=(np.hypot(x-CABIN[0],z-CABIN[1])>13)&(np.hypot(x-CAMP[0],z-CAMP[1])>9)&(np.hypot(x-PAV[0],z-PAV[1])>9)
    if tall:
        # open views: pavilion to the lake, cabin and jetty to the lake, oak hill to the north west, falls to the path
        def cone(c,az,half,L): dx,dz=x-c[0],z-c[1]; r=np.hypot(dx,dz); a=np.angle(np.exp(1j*(np.arctan2(dz,dx)-az))); return (r<L)&(np.abs(a)<half)
        m&=~cone(PAV,.62,.62,95)&~cone(CABIN,np.pi-.15,.75,55)&~cone(OAK,-2.35,.55,70)&~cone((144,-170),-.75,.35,34)&~cone(CAMP,-1.57,.9,30)
    return m
pts=hand.copy(); rad=hr.copy()
def scatter(n,dens,kinds,spc,rp,srange=(.8,1.15),region=316,grid=None):
    global pts,rad
    x=rng.uniform(-region,region,n);z=rng.uniform(-region,region,n); p=dens(x,z); m=(rng.random(n)<p)&free(x,z,rp); x,z=x[m],z[m]; c=0
    cell={}; cs=8.
    for i,(a,b) in enumerate(pts): cell.setdefault((int(a//cs),int(b//cs)),[]).append((a,b,rad[i]))
    newp=[];newr=[]
    for a,b in zip(x,z):
        i,j=int(a//cs),int(b//cs); sp=spc*rng.uniform(.8,1.25); ok=True
        for u in range(i-1,i+2):
            for v in range(j-1,j+2):
                for q in cell.get((u,v),()):
                    if (q[0]-a)**2+(q[1]-b)**2<((sp+q[2])*.5+.0)**2*1.0: ok=False;break
                if not ok:break
            if not ok:break
        if not ok: continue
        cell.setdefault((i,j),[]).append((a,b,sp)); newp.append((a,b));newr.append(sp); k=kinds(a,b); put(k,a,b,rng.uniform(*srange)); c+=1
    if newp: pts=np.r_[pts,np.array(newp)];rad=np.r_[rad,newr]
    print('  placed',c)
F=lambda x,z:S('forest',x,z)
def dom(k): return lambda x,z:np.clip((S(k,x,z)-.30)*2.6,0,1)*F(x,z)
rb=lambda x,z:ss(255,318,np.maximum(np.abs(x),np.abs(z)))
scatter(26000,dom('pine'),lambda a,b:('pine' if fbm(np.array([[a/45]]),np.array([[b/45]]),2,7)[0,0]>.17 else rng.choice(['spruce','spruce2'],p=[.62,.38])),4.7,3.5)
scatter(9000,dom('birch'),lambda a,b:rng.choice(['birch','birch2'],p=[.6,.4]),3.5,2.1,(.78,1.12))
scatter(9000,dom('leaf'),lambda a,b:rng.choice(['maple','beech','birch','spruce2'],p=[.44,.38,.10,.08]),6.4,3.0,(.78,1.15))
scatter(9000,lambda x,z:rb(x,z)*.8,lambda a,b:rng.choice(['spruce','spruce2','beech','maple'],p=[.42,.28,.16,.14]),5.6,3.0)
# loose single trees on open ground
scatter(900,lambda x,z:(1-F(x,z))*.25*(1-S('flowers',x,z)*.9)*ss(12,40,S('dl',x,z)),lambda a,b:rng.choice(['maple','birch','spruce2','cherry'],p=[.40,.30,.24,.06]),15,4.0,(.7,1.0))
edge=lambda x,z:np.clip(1-np.abs(F(x,z)-.45)*2.2,0,1)
scatter(9000,lambda x,z:edge(x,z)*.55+.02,lambda a,b:rng.choice(['bush','bush2','sapling'],p=[.45,.27,.28]),3.2,1.9,(.7,1.25))
scatter(2600,lambda x,z:F(x,z)*.35,lambda a,b:rng.choice(['sapling','bush'],p=[.6,.4]),3.0,2.0,(.6,1.2))
for x,z,k,s in ((106,3.5,'bush2',.9),(108.5,-19,'bush2',1.0),(89,-20,'bush',.8),(70,9.5,'bush2',.75),(-191,-56,'bush',.7),(-26,113.5,'bush2',.7)): put(k,x,z,s)
T=np.array(T); y=S('h',T[:,1],T[:,2]); print('trees',len(T),{KIND[i]:int((T[:,0]==i).sum()) for i in range(len(KIND))})
trees=np.c_[T[:,0],T[:,1],y-.06,T[:,2],T[:,3],T[:,4],T[:,5]].astype('f4')
# far trees: mountain sides outside the core
n=60000; r=np.sqrt(rng.uniform(300**2,1150**2,n)); a=rng.uniform(0,6.2832,n); x=r*np.cos(a);z=r*np.sin(a); m=(np.maximum(np.abs(x),np.abs(z))>322); x,z=x[m],z[m]; h=Ho(x,z); e=4.; sl=np.hypot(Ho(x+e,z)-Ho(x-e,z),Ho(x,z+e)-Ho(x,z-e))/(2*e); nn=fbm((x/130)[None],(z/130)[None],3,205)[0]
p=ss(1.15,.55,sl)*ss(330,190,h+60*nn)*ss(-.42,.05,nn+.25)*np.clip(1.1-r[m]/1700,.35,1); q=rng.random(len(x))<p; x,z,h=x[q],z[q],h[q]; order=rng.permutation(len(x)); keep=[]; occ=set()
for i in order:
    c=(int(x[i]//5.6),int(z[i]//5.6))
    if c in occ: continue
    occ.add(c); keep.append(i)
keep=np.array(keep)[:11000]; x,z,h=x[keep],z[keep],h[keep]; kk=np.where(rng.random(len(x))<ss(150,60,h)*.13,rng.choice([K['maple'],K['beech']],len(x)),rng.choice([K['spruce'],K['spruce'],K['spruce2'],K['pine']],len(x)))
far=np.c_[kk,x,h-.3,z,rng.uniform(.85,1.35,len(x)),rng.uniform(0,6.28,len(x)),rng.random(len(x))].astype('f4'); print('far trees',len(far))
pickle.dump(dict(kinds=KIND,trees=trees,far=far),open('build/place.pkl','wb'))
