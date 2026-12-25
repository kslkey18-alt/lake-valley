import numpy as np, json, os
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from noise import *; from layout import *
rng=np.random.default_rng(4)
# ---------- shapes
def lakeR(th):
    return 88+15*np.cos(th-0.35)+10*np.cos(2*th+0.9)+6.5*np.cos(3*th-0.6)+3.5*np.cos(5*th+1.7)+1.8*np.cos(9*th+.4)
LC=(-42.,30.)
def lake_d(X,Z):
    x=(X-LC[0])/1.12; z=(Z-LC[1])/.93; r=np.hypot(x,z); th=np.arctan2(z,x); return (r-lakeR(th))
def gauss(X,Z,c,sx,sz,rot=0):
    x=X-c[0];z=Z-c[1];a=x*np.cos(rot)+z*np.sin(rot);b=-x*np.sin(rot)+z*np.cos(rot); return np.exp(-.5*((a/sx)**2+(b/sz)**2))
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b*(1-h)+a*h+k*h*(1-h)
def cliffline(X,Z):
    # signed distance to the line of the fall, positive uphill (north east)
    n=np.array([.42,-.907]); d=(X-FALL[0])*n[0]+(Z-FALL[1])*n[1]; t=(X-FALL[0])*.907+(Z-FALL[1])*.42
    return d+5*fbm(X/28,Z/28,3,91)+.012*t*t*np.exp(-np.abs(t)/60), t
def base(X,Z):
    d=lake_d(X,Z); dp=np.maximum(d,0)
    h=np.where(d>0,.035*dp+.0016*np.minimum(dp,34)**2+.052*np.maximum(dp-26,0), 0)
    und=np.minimum(-d,0)*0
    inn=np.maximum(-d,0); h=np.where(d<=0,-(.075*inn+.0032*np.minimum(inn,34)**2)*(1-ss(40,90,inn)*.18),h)
    far=ss(4,46,d)
    h=h+27*gauss(X,Z,(-199,-60),46,56,.35)*ss(0,40,d)+7*gauss(X,Z,OAK,30,34)+4*gauss(X,Z,(128,70),40,60)+2.6*gauss(X,Z,(104,-14),26,30)+6*gauss(X,Z,(-60,-190),70,40)+5*gauss(X,Z,(40,250),80,40)
    h+=far*(2.6*fbm(X/85,Z/85,3,5)+.55*fbm(X/19,Z/19,3,8))
    # fall plateau
    c,t=cliffline(X,Z); w=np.exp(-(t/58)**4); up=ss(-.7,1.5+3.*ss(6,40,np.abs(t)),c)*11.5*w+ss(-30,60,c)*(5+7*(1-w))*np.exp(-(t/150)**2)
    h+=up
    r=np.hypot(X,Z); h+=.0011*np.maximum(r-235,0)**2*(1-ss(330,520,r))+ss(330,520,r)*np.minimum(.0011*np.maximum(r-235,0)**2,60)
    return h,d
# ---------- outer world
def axis(size,n): return (np.arange(n)+.5)/n*size-size/2
ao=axis(OUT,ON); XO,ZO=np.meshgrid(ao,ao); r=np.hypot(XO,ZO); th=np.arctan2(ZO,XO)
bO,_=base(XO,ZO)
def bump(a,c,w): d=np.angle(np.exp(1j*(a-c))); return np.exp(-(d/w)**2)
west=np.pi # x negative
amp=430+430*bump(th,-2.35,.55)+260*bump(th,-1.25,.5)+240*bump(th,-.2,.6)+130*bump(th,1.25,.6)-330*bump(th,np.pi-.12,.42)-120*bump(th,2.4,.4)
ring=ss(330,1500,r)*(1-.45*ss(1700,2560,r))
wx=XO+90*fbm(XO/420,ZO/420,3,40); wz=ZO+90*fbm(XO/420,ZO/420,3,44)
m=ridged(wx/760,wz/760,7,60,2.05,.5); m=np.clip(m-.18,0,None)
foot=ss(300,700,r)*(26+34*fbm(XO/260,ZO/260,4,70))
hO=bO+foot+amp*ring*(.12+1.35*m**1.25)
if not os.path.exists('build/outer_er.npy'):
    e=erode(hO.copy()*1.0,900000,3,5.0,rad=2,cap=3.5,ero=.22,dep=.2,life=70); np.save('build/outer_er.npy',e)
e=np.load('build/outer_er.npy'); k=ss(360,560,r); hO=hO*(1-k)+e*k
hO=np.where(r>700,hO,hO)
# ---------- core
ac=axis(CORE,CN); X,Z=np.meshgrid(ac,ac); h,dl=base(X,Z)
h=np.where(dl<0,h*(1-ss(-6,-22,dl))+gaussian_filter(h,14)*ss(-6,-22,dl),h)
ISL=(-82.,2.); di=np.hypot((X-ISL[0])/1.35,Z-ISL[1])+2.2*fbm(X/7,Z/7,3,77); hi=np.where(di<10,2.1-.021*di**2,-.0-.22*(di-10)); h=np.maximum(h,np.where(dl<-4,hi,-99)); dl=np.where((di<16)&(dl<-4),np.maximum(dl,(10-di)*-1*-1 if False else (10-di)),dl)
from scipy.ndimage import distance_transform_edt, label
lb,_=label(h<0); lk=lb==lb[int((30+320)/.625),int((-20+320)/.625)]; dl=np.where(lk,-distance_transform_edt(lk),distance_transform_edt(~lk))*CORE/CN; dl=gaussian_filter(dl,1.2)
def outer_at(x,z,src=None):
    src=hO if src is None else src
    return map_coordinates(src,[(z+OUT/2)/OUT*ON-.5,(x+OUT/2)/OUT*ON-.5],order=3,mode='nearest')
edge=ss(250,312,np.maximum(np.abs(X),np.abs(Z))); h=h*(1-edge)+outer_at(X,Z)*edge
h+=.07*fbm(X/4.5,Z/4.5,3,21)*ss(-3,6,dl)*(1-edge)
stream=curve(STREAM,.25); loop=curve(LOOP,.25); spur=curve(SPUR,.25); jp=curve(JPATH,.25,0) if len(JPATH)>3 else np.c_[np.interp(np.linspace(0,1,80),[0,.5,1],[p[0] for p in JPATH]),np.interp(np.linspace(0,1,80),[0,.5,1],[p[1] for p in JPATH])]
cp=np.c_[np.interp(np.linspace(0,1,60),[0,.5,1],[p[0] for p in CAMPP]),np.interp(np.linspace(0,1,60),[0,.5,1],[p[1] for p in CAMPP])]
def samp(f,x,z,o=1): return map_coordinates(f,[(z+CORE/2)/CORE*CN-.5,(x+CORE/2)/CORE*CN-.5],order=o,mode='nearest')
P=np.c_[X.ravel(),Z.ravel()]
# stream profile: monotone, pool, fall, small cascades
sh=samp(gaussian_filter(h,6),stream[:,0],stream[:,1]); S=np.arange(len(stream))*.25
iF=np.argmin(np.hypot(stream[:,0]-FALL[0],stream[:,1]-FALL[1])); iP=np.argmin(np.hypot(stream[:,0]-POOL[0],stream[:,1]-POOL[1]))
print('stream len',S[-1],'fall at',S[iF],'pool',S[iP],'terrain at fall/pool/mouth',sh[iF],sh[iP],sh[-60])
wl=sh-.75; wl=np.minimum.accumulate(wl)
mouth=np.argmax(lake_d(stream[:,0],stream[:,1])<3); 
poolY=wl[iP+24]; topY=max(wl[iF-20],poolY+10)
# lower part: from the pool to the lake
n=mouth-(iP+36); t=np.linspace(0,1,n); prof=poolY*(1-t)**1.12
q=np.arange(n)*.25; cas=.16*np.sin(q/7.5+1.3*np.sin(q/23)); prof=np.minimum.accumulate(prof+cas*np.minimum(1,(1-t)*6)*np.minimum(1,t*8))
W=np.empty(len(S)); W[:iF]=np.maximum(wl[:iF],topY); W[:iF]=np.minimum.accumulate(W[:iF]); W[:iF]-=W[iF-1]-topY; W[iF:iP+36]=poolY; W[iP+36:mouth]=prof; W[mouth:]=0
W[iF-1:iF+1]=topY
W=np.where(np.arange(len(S))<iF, W, np.maximum(W,0))
Ws=W.copy(); Ws[iP+36:]=gaussian_filter(W,3)[iP+36:]
tree=cKDTree(stream); ds,ix=tree.query(P); ds=ds.reshape(X.shape); ix=ix.reshape(X.shape)
wob=fbm(X/6,Z/6,3,33)*.55; wid=1.55+.45*np.sin(S/17)+.25*np.sin(S/6.3); wid[:iF]=1.5; hw=wid[ix]+wob
nearF=(ix>=iF)
wy=Ws[ix]; bed=wy-.34-.10*fbm(X/2.2,Z/2.2,2,35)
bank=ss(0,1,(ds-hw*.55)/(1.5)); prof_=bed+(wy+.42-bed)*bank+np.maximum(ds-hw-1.0,0)*.38
inl=lake_d(X,Z); mk=ss(-6,4,inl)
carve=np.minimum(h,prof_)
far=ss(5,11,ds); lift=np.maximum(carve,np.where(ds<hw+2.6,np.minimum(prof_,wy+.5),-99)) # keep banks above the water
hs=np.where(ds<13,lift,h); h=h*(1-mk)+hs*mk
# pool under the fall
pd=np.hypot((X-POOL[0])/1.15,Z-POOL[1])+1.2*fbm(X/5,Z/5,3,55); pr=7.4
inp=ss(pr+3.2,pr-1.0,pd); cd,ct=cliffline(X,Z)
bowl=poolY-1.5*ss(pr,pr-5,pd)-.3; 
h=np.where((pd<pr+4)&(cd<1.0),h*(1-inp)+bowl*inp,h)
rim=(pd>pr-1)&(pd<pr+4)&(cd<0)&(ds>3); h=np.where(rim,np.maximum(h,poolY+.25*ss(pr-.4,pr+1.5,pd)),h)
# ---------- terraces for buildings
def flat(h,c,rad,soft,y,rot=0,sx=1,sz=1):
    x=X-c[0];z=Z-c[1]; a=(x*np.cos(rot)+z*np.sin(rot))/sx; b=(-x*np.sin(rot)+z*np.cos(rot))/sz; d=np.hypot(a,b); k=ss(rad+soft,rad,d); return h*(1-k)+y*k
yc=float(samp(gaussian_filter(h,8),*map(np.array,([CABIN[0]],[CABIN[1]])))[0]); h=flat(h,CABIN,9,12,yc)
yp=float(samp(gaussian_filter(h,6),np.array([PAV[0]]),np.array([PAV[1]]))[0]); h=flat(h,PAV,6.5,10,yp)
ycamp=float(samp(gaussian_filter(h,6),np.array([CAMP[0]]),np.array([CAMP[1]]))[0]); h=flat(h,CAMP,4.0,6,ycamp)
# ---------- paths
allp=np.r_[loop,spur,jp,cp]; pt=cKDTree(allp); dp,ip=pt.query(P); dp=dp.reshape(X.shape); ip=ip.reshape(X.shape)
hsm=gaussian_filter(h,5); ph=samp(hsm,allp[:,0],allp[:,1])
# smooth height along each path
def smooth_seg(a,b,s): ph[a:b]=gaussian_filter(ph[a:b],s,mode='nearest')
o=0
for c in (loop,spur,jp,cp): smooth_seg(o,o+len(c),16); o+=len(c)
pw=.95+.22*fbm(X/7,Z/7,3,61); py=ph[ip]
streamclear=ss(hw+.6,hw+3.2,ds); clr=np.where(ix>iF-30,streamclear,1.0); shoreclear=ss(-1.2,.6,dl)
kp=ss(pw+2.4,pw*.6,dp)*clr*shoreclear
h=h*(1-kp)+(py-.05)*kp - .045*ss(pw+.15,pw-.35,dp)*clr*shoreclear
# ---------- boardwalk stretch stays in shallow marsh: lower ground there a little
# ---------- masks
gy,gx=np.gradient(h,CORE/CN); slope=np.hypot(gx,gy); ny=1/np.sqrt(1+slope**2)
n1=fbm(X/9,Z/9,4,101); n2=fbm(X/2.3,Z/2.3,3,102); n3=fbm(X/40,Z/40,3,103)
path=ss(pw+.35,pw-.30,dp+.35*n2)*clr*ss(-.2,.8,dl)
shore=ss(3.4,.4,dl+1.6*n1+.6*n2)
beach=gauss(X,Z,(-34,116),36,13,.05); beachd=ss(.25,.7,beach+.25*n1)*ss(16,9,dl)
streambed=ss(hw+.55,hw-.25,ds+.3*n2)*(1-shore*0)*np.where(inl>-8,1,0); poolm=ss(pr+.6,pr-1,pd)*(cd<2)
pebble=np.clip(np.maximum.reduce([shore,beachd,streambed,poolm,(dl<0)*1.0]),0,1)
rock=ss(.62,1.05,slope+.28*n1)*(1-pebble*.6); rock=np.maximum(rock,ss(-1.0,0,cd)*ss(9,5.5,cd)*np.exp(-(ct/50)**4)*ss(.35,.7,slope))
# woodland density field by kind: 0 pine/spruce, 1 birch, 2 broadleaf, 3 open meadow
def blob(c,sx,sz,rot=0): return gauss(X,Z,c,sx,sz,rot)
pine=np.maximum.reduce([blob((-70,-150),100,34),blob((-150,-125),46,34,.5),blob((60,-190),90,34),blob((-262,-70),34,110),blob((190,-150),44,60),blob((-215,60),26,60),blob((30,-160),60,22)])
birch=np.maximum.reduce([blob((98,-86),27,24),blob((130,-108),26,20),blob((22,-108),16,14),blob((-105,-95),30,14)])
leaf=np.maximum.reduce([blob((165,-30),34,60),blob((190,60),40,70),blob((150,200),60,44),blob((20,215),70,26),blob((-90,180),70,34),blob((-190,120),44,50),blob((30,-45),15,14)])
meadow=np.maximum.reduce([blob((104,112),36,46),blob((66,196),48,30),blob((30,150),36,18),blob((128,40),24,30)])
forest=np.clip(ss(.30,.62,np.maximum.reduce([pine,birch*.9,leaf*.85])+.16*n3+.12*n1),0,1)*(1-path)
litter=forest*(1-pebble)*ss(.25,.6,forest+.3*n1)
flowers=ss(.32,.62,meadow+.18*n1+.1*n3)*(1-forest)*(1-path)*(1-pebble)*(1-rock)
grass=(1-path)*(1-pebble)*(1-rock)*(1-litter*.78)
wet=np.clip(np.maximum(ss(9,1,dl),ss(6,1.5,ds-hw)*(ix>iF-20)),0,1)
marsh=blob((-124,98),24,18,.6)*ss(-9,-1,dl)*ss(7,1,dl)
print('cabin y',yc,'pav y',yp,'camp y',ycamp,'pool',poolY,'top',topY,'min/max',h.min(),h.max())
# outer keeps the core heights where they overlap
co=np.maximum(np.abs(XO),np.abs(ZO))<CORE/2-4
hc=zoom(h,1/8,order=1) if False else samp(gaussian_filter(h,3),XO[co],ZO[co]); hO2=hO.copy(); hO2[co]=hc
np.savez_compressed('build/terrain.npz',h=h.astype('f4'),hO=hO2.astype('f4'),path=path.astype('f4'),pebble=pebble.astype('f4'),rock=rock.astype('f4'),litter=litter.astype('f4'),forest=forest.astype('f4'),
  pine=pine.astype('f4'),birch=birch.astype('f4'),leaf=leaf.astype('f4'),flowers=flowers.astype('f4'),grass=grass.astype('f4'),wet=wet.astype('f4'),marsh=marsh.astype('f4'),dl=dl.astype('f4'),ds=ds.astype('f4'),dp=dp.astype('f4'),hw=hw.astype('f4'),
  slope=slope.astype('f4'),cd=cd.astype('f4'),ct=ct.astype('f4'),pd=pd.astype('f4'),n1=n1.astype('f4'),n2=n2.astype('f4'),n3=n3.astype('f4'),
  stream=stream,sW=Ws,swid=wid,iF=iF,iP=iP,mouth=mouth,poolY=poolY,topY=topY,loop=loop,spur=spur,jp=jp,cp=cp,yc=yc,yp=yp,ycamp=ycamp)
