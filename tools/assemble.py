"""Puts the built things and the small plants into the valley; writes models, light copies, lights, colliders and places to visit."""
import numpy as np, json, pickle, sys
from props import *; import props as PR
from scipy.spatial import cKDTree
rng=np.random.default_rng(2026); T=Tracer(); MODELS=[]; PROPS=[]; BV={}
P0=pickle.load(open('build/place.pkl','rb')); trees=P0['trees']; txz=trees[:,[1,3]]; trk=cKDTree(txz)
def model(name,parts,ao=True,ground=None,maxd=1.3,**extra):
    """parts: list of LOD parts, first one carries the light copy"""
    L=[]
    for i,p in enumerate(parts):
        m=fixwind(p.done())
        if ao: m=bake_ao(m,ground if i==0 or ground is None else ground,maxd,72)
        if extra.get('glow'): m['a']=np.where(m['m']==EMIT,.2,m['a'])
        L.append(m)
    MODELS.append(dict(name=name,lods=L,extra=extra)); px=getattr(parts[0],'px',[])
    if px: BV[name]=T.add(px)
    print('%-10s'%name,[len(l['f']) for l in L],[len(l['v']) for l in L],flush=True)
def place(name,x,z,yaw=0.,s=1.,y=None,dy=0.,**k):
    y=Y(x,z) if y is None else y; d=dict(m=name,p=[round(float(x),3),round(float(y+dy),3),round(float(z),3)],y=round(float(yaw),4),s=round(float(s),3),**k)
    if name in BV and k.get('trace',True): d['b']=BV[name]
    d.pop('trace',None); PROPS.append(d); return d
def world(d,l): R=ry(d['y']); return (R@np.asarray(l,float)*d['s']+np.array(d['p']))
LIGHTS=[]; FIRES=[]; FLOORS=[]; WALLS=[]; SPOTS=[]; SEATS=[]
def light(d,l,r=11.,c=(1.0,.69,.40),k=2.2,flick=0,always=0): p=world(d,l); LIGHTS.append([*np.round(p,2).tolist(),r,*[round(x*k,3) for x in c],flick,always])
def floor(d,f): c=world(d,[f['c'][0],0,f['c'][1]]); FLOORS.append(dict(x=round(c[0],3),z=round(c[2],3),yaw=d['y'],hw=f['h'][0],hl=f['h'][1],**({'y':round(d['p'][1]+f['y'],3)} if 'y' in f else {'ramp':[round(d['p'][1]+v,3) for v in f['ramp']]} if 'ramp' in f else {'arch':[round(d['p'][1],3),f['arch'][0],f['arch'][1]]})))
def wall(d,w): c=world(d,[w['c'][0],0,w['c'][1]]); WALLS.append([round(c[0],3),round(c[2],3),round(d['y'],4),w['h'][0]*d['s'],w['h'][1]*d['s'],round(d['p'][1]+w.get('y',[-1,3])[0],2),round(d['p'][1]+w.get('y',[-1,3])[1],2)])
yc,yp,ycp=float(D['yc']),float(D['yp']),float(D['ycamp'])
# cabin
ext,chm,inn,hrt,sml=CB.cabin(); low,chl=CB.cabin1(); CB.HW.Q=1.; model('cabin',[ext,low],ground=-.05,maxd=1.6); model('chimney',[chm,chl],ground=-.05,maxd=.8)
for n_,p_,d_ in(('cabin_in',inn,1.0),('hearth',hrt,.7),('cabin_things',sml,.35)):
    p_.px=[]; model(n_,[p_],maxd=d_,glow=1)
C=place('cabin',*CABIN,-np.pi/2,y=yc); place('cabin_in',*CABIN,-np.pi/2,y=yc,near=24); place('chimney',*CABIN,-np.pi/2,y=yc); place('hearth',*CABIN,-np.pi/2,y=yc,near=24); place('cabin_things',*CABIN,-np.pi/2,y=yc,near=11)
for f in COL['floors']: floor(C,f)
for w in COL['walls']: wall(C,w)
W2,D2,FL,WH=CB.W2,CB.D2,CB.FL,CB.WH; top=FL+WH+.10; py=top+.02-.26; pz=D2+2.35
light(C,(1.2,top-.53,-1.2),7.5,k=1.5,always=1);light(C,(-1.9,top-.53,.4),7.0,k=1.2,always=1); light(C,(-1.02,py-.36,pz-.24),12); light(C,(3.40,FL+.46,0),7.5,(1.,.52,.22),2.4,1,1)
FIRES.append([*np.round(world(C,(3.62,FL+.20,0)),3).tolist(),.115,.27,.19,1]); SMOKE=np.round(world(C,(W2+.44,top+CB.RH+.10+1.1,-.1)),2).tolist()
SEATS.append(dict(n='摇椅',p=np.round(world(C,(2.35,FL+1.12,D2+1.12)),2).tolist(),yaw=-90,at=np.round(world(C,(2.35,0,D2+1.75)),2).tolist()))
SEATS.append(dict(n='壁炉边',p=np.round(world(C,(1.70,FL+1.13,.62)),2).tolist(),yaw=0,look=np.round(world(C,(3.62,FL+.45,.0)),2).tolist(),at=np.round(world(C,(1.2,0,.7)),2).tolist()))
# bridge: follow the path across the stream
lp=D['loop']; i=int(np.argmin(np.hypot(*(lp-np.array(BRIDGE)).T))); st=D['stream']; j=int(np.argmin(np.hypot(*(st-lp[i]).T))); sd=unit(st[j+4]-st[j-4]); ax=np.array([-sd[1],sd[0]]); ptd=unit(lp[i+14]-lp[i-14]); ax=ax if ax@ptd>0 else -ax; ax=unit(ax+ptd*.8); yaw=np.arctan2(-ax[1],ax[0]); c=st[j]; wy=D['sW'][j]
ends=[Y(*(c+ax*e)) for e in(-4.45,4.45)]; by=max(ends)*.5+min(ends)*.5; model('bridge',[bridge()],maxd=1.1); B=place('bridge',c[0],c[1],yaw,y=by-.02); floor(B,dict(c=[0,0],h=[4.5,.80],arch=[.72,4.3])); 
for sg in(-1,1): wall(B,dict(c=[0,sg*.88],h=[4.25,.07],y=[-.6,2.2]))
light(B,(-4.2,1.25,.88),9.5,k=1.8); light(B,(4.2,1.25,-.88),9.5,k=1.8); print('bridge at',c,'water',wy,'ends',ends)
# jetty: towards the open lake
jd=unit(np.array([-.985,.12])); jy=np.arctan2(jd[0],jd[1]); x,z=80.,11.8; 
while float(S('dl',[x],[z])[0])>1.0: x+=jd[0]*.25;z+=jd[1]*.25
x-=jd[0]*2.2;z-=jd[1]*2.2; model('jetty',[jetty()],maxd=1.0); J=place('jetty',x,z,jy,y=0.); floor(J,dict(c=[0,11.],h=[.88,11.2],y=.645)); floor(J,dict(c=[0,23.8],h=[2.62,1.82],y=.645)); print('jetty shore',x,z,Y(x,z))
floor(J,dict(c=[0,-.55],h=[.88,.62],ramp=[min(.62,Y(x-jd[0]*1.1,z-jd[1]*1.1)),.645])) if Y(x,z)<.5 else None
JE=[(-2.66,24.),(2.66,24.)]
for q in(-1,1): wall(J,dict(c=[q*1.15,23.85],h=[.42,.62],y=[0,2]))
light(J,(-.85+.36,2.35,1.0),10,k=1.9); light(J,(2.28,2.2,25.5),12,k=2.2); JET=dict(x=float(x),z=float(z),yaw=float(jy))
SEATS.append(dict(n='码头躺椅',p=np.round(world(J,(-1.15,1.55,23.9)),2).tolist(),yaw=round(float(np.degrees(np.pi-jy)),1),at=np.round(world(J,(-.2,0,23.0)),2).tolist()))
b=boat(); model('boat',[b],maxd=.8); bp=world(J,(3.75,0,20.2)); BO=place('boat',bp[0],bp[2],jy+.10,y=-.17,bob=1); 
# pavilion
model('pavilion',[pavilion()],maxd=1.5,ground=-.5); view=None
V_=place('pavilion',*PAV,-(.62)+np.pi/3*0,y=yp+.10); a0=np.pi/6
floor(V_,dict(c=[0,0],h=[2.75,2.75],y=.17))
for k in range(6):
    if k in(0,3): continue
    a=(k+.5)*np.pi/3+np.pi/6; WALLS.append([round(float(PAV[0]+np.cos(a+V_['y']*-1*-1*0)*0),3),0,0,0,0,0,0]); WALLS.pop()
    l=np.array([np.cos(a)*2.42,0,np.sin(a)*2.42]); w=world(V_,l); WALLS.append([round(w[0],3),round(w[2],3),round(float(V_['y']+np.pi/2-a),4),1.38,.12,round(yp-1,2),round(yp+3,2)]); l=np.array([np.cos(a)*2.05,0,np.sin(a)*2.05]); w=world(V_,l); WALLS.append([round(w[0],3),round(w[2],3),round(float(V_['y']+np.pi/2-a),4),1.0,.16,round(yp-1,2),round(yp+3,2)])
light(V_,(0,.17+2.62+.10+1.72-1.05+.2,0),12,k=2.4); sa=world(V_,(1.6,1.35,0)); SEATS.append(dict(n='凉亭',p=np.round(world(V_,(1.2,1.42,-.2)),2).tolist(),yaw=0,at=np.round(world(V_,(.9,0,0)),2).tolist()))
# swing under the big oak: find a stout, fairly level limb
tr=pickle.load(open('build/t_oak.pkl','rb')); ot=trees[trees[:,0]==0][0]; sk=tr['skel']; Np,pr,rad=sk; best=None
for k in range(1,len(Np)):
    p=Np[k]; q=Np[pr[k]]; h=np.hypot(p[0],p[2]); 
    if 3.4<p[1]*ot[4]<5.6 and 2.9<h*ot[4]<5.0 and rad[k]>.055:
        sc=-abs(rad[k]-.13)*3-abs(p[1]*ot[4]-4.3)*.5-abs(p[1]-q[1])/np.linalg.norm(p-q)*.4-abs(h*ot[4]-3.9)*.3
        w=ry(ot[5])@p; sc+=.25*(w@np.array([-.6,0,-.8]))/h
        if best is None or sc>best[0]: best=(sc,k)
k=best[1]; lp3=Np[k]*ot[4]; d=Np[k]-Np[pr[k]]; w=ry(ot[5])@lp3+np.array([ot[1],ot[2],ot[3]]); dw=ry(ot[5])@d; gy=Y(w[0],w[2]); print('swing limb',np.round(w,2),'r',rad[k]*ot[4],'above ground',w[1]-gy)
model('swing',[swing(float(w[1]-gy)-.12)],maxd=.5,flex=0); SW=place('swing',w[0],w[2],np.arctan2(-dw[2],dw[0]),y=gy,swing=float(w[1]-gy)); 
sy=SW['y']; SEATS.append(dict(n='秋千',p=[round(float(w[0]),2),round(gy+1.32,2),round(float(w[2]),2)],yaw=round(float(np.degrees(-sy)),1),at=[round(float(w[0]),2),0,round(float(w[2]),2)],swing=round(float(w[1]-gy),2)))
# camp, benches, picnic, signs
model('camp',[camp()],ground=0.,maxd=.8); K=place('camp',*CAMP,.4,y=ycp); light(K,(0,.55,0),11,(1.,.45,.15),3.2,1); FIRES.append([*np.round(world(K,(0,.09,0)),3).tolist(),.19,.33,.12,0]); wall(K,dict(c=[0,0],h=[.62,.62],y=[-1,1]))
for a,l in((-.95,1.55),(1.35,1.7),(3.1,1.35)): WALLS.append([round(float(world(K,(1.75*np.cos(a),0,1.75*np.sin(a)))[0]),3),round(float(world(K,(1.75*np.cos(a),0,1.75*np.sin(a)))[2]),3),round(float(K['y']+np.pi/2-a),4),l/2,.20,ycp-1,ycp+.8])
SEATS.append(dict(n='篝火边',p=np.round(world(K,(1.75*np.cos(1.35),.98,1.75*np.sin(1.35))),2).tolist(),yaw=round(float(np.degrees(-np.arctan2(1,0)+0)),1) if False else 0,at=np.round(world(K,(1.3*np.cos(2.2),0,1.3*np.sin(2.2))),2).tolist(),look=np.round(world(K,(0,.4,-1.2)),2).tolist()))
model('bench',[bench()],maxd=.7)
def bench_at(x,z,face,n): # face: heading of the sitter
    f=np.array([np.sin(np.radians(face)),-np.cos(np.radians(face))]); d=place('bench',x,z,np.arctan2(f[0],f[1]),dy=.0); wall(d,dict(c=[0,0],h=[.88,.26],y=[-1,1])); y=d['p'][1]; SEATS.append(dict(n=n,p=[round(x+f[0]*.05,2),round(y+1.16,2),round(z+f[1]*.05,2)],yaw=face,at=[round(x+f[0]*.8,2),0,round(z+f[1]*.8,2)]))
bench_at(103.6,99,-105,'花田长椅'); bench_at(-160.6,54,95,'湖西长椅'); bench_at(139.5,-172.5,55,'瀑布长椅'); bench_at(-20,-139.5,190,'林间长椅')
gx,gz=np.meshgrid(np.arange(-7.5,7.6,.5),np.arange(-7.5,7.6,.5)); gx=gx.ravel()+OAK[0]; gz=gz.ravel()+OAK[1]; e=1.0
sl=np.hypot(S('h',gx+e,gz)-S('h',gx-e,gz),S('h',gx,gz+e)-S('h',gx,gz-e))/(2*e); rr=np.hypot(gx-OAK[0],gz-OAK[1]); bad=(rr<3.2)|(S('dp',gx,gz)<2.0)|(np.hypot(gx-w[0],gz-w[2])<3.0)|(np.array([trk.query([a,b])[0] if np.hypot(a-OAK[0],b-OAK[1])>1 else 9 for a,b in zip(gx,gz)])<1.9)&(rr>3.2)
k=int(np.argmin(sl+bad*9+.02*np.hypot(gx-OAK[0]+4.5,gz-OAK[1]+4.5))); pk=(gx[k],gz[k]); print('picnic at',pk,'slope',sl[k])
pn=picnic(); pR=ry(.5); ph=lambda V:(lambda q:S('h',q[:,0],q[:,2])-Y(*pk))((pR@np.asarray(V,float).T).T+[pk[0],0,pk[1]])
def lift(t): t=np.array(t,float); f=t.reshape(-1,3); f[:,1]+=ph(f); return f.reshape(t.shape)
for i,q in enumerate(pn.px): pn.px[i]=(lift(q[0]),)+tuple(q[1:])
_d=pn.done
def conf():
    m=_d(); m['v']=np.array(m['v'],float); h=ph(m['v']); g=np.c_[ph(m['v']+[.2,0,0])-ph(m['v']-[.2,0,0]),ph(m['v']+[0,0,.2])-ph(m['v']-[0,0,.2])]/.4; m['v'][:,1]+=h; n=np.array(m['n'],float); n[:,0]-=g[:,0]*n[:,1]; n[:,2]-=g[:,1]*n[:,1]; m['n']=n/np.linalg.norm(n,axis=1,keepdims=True); return m
pn.done=conf; model('picnic',[pn],maxd=.4); place('picnic',pk[0],pk[1],.5,dy=.045)
model('rockA',[rockpart(101),rockpart(101,sub=2),rockpart(101,sub=1)],ground=-.12,maxd=.9);model('rockB',[rockpart(103,flat=.6),rockpart(103,sub=2,flat=.6),rockpart(103,sub=1,flat=.6)],ground=-.12,maxd=.9);model('rockC',[rockpart(107,flat=1.05,cuts=12),rockpart(107,sub=2,flat=1.05,cuts=12),rockpart(107,sub=1,flat=1.05,cuts=12)],ground=-.12,maxd=.9);model('rockD',[rockpart(109,flat=.5,rough=.07),rockpart(109,sub=2,flat=.5,rough=.07),rockpart(109,sub=1,flat=.5,rough=.07)],ground=-.12,maxd=.9);model('rockE',[rockpart(113,flat=.85,cuts=14),rockpart(113,sub=2,flat=.85,cuts=14),rockpart(113,sub=1,flat=.85,cuts=14)],ground=-.12,maxd=.9)
RK=['rockA','rockB','rockC','rockD','rockE']; rocks=[]
def ok(x,z,rp=1.2): return S('dp',[x],[z])[0]>rp and np.hypot(x-CABIN[0],z-CABIN[1])>10 and np.hypot(x-c[0],z-c[1])>5.0 and np.hypot(x-PAV[0],z-PAV[1])>5 and abs((x-JET['x'])*jd[1]-(z-JET['z'])*jd[0])>(3.6 if (x-JET['x'])*jd[0]+(z-JET['z'])*jd[1]>-4 else 0) and np.hypot(x-CAMP[0],z-CAMP[1])>3.2 and trk.query([x,z])[0]>1.1
def rk(x,z,s,sink=.18,y=None): k=RK[rng.integers(5)]; rocks.append((x,z,s)); place(k,x,z,rng.uniform(0,6.28),s,y=(Y(x,z) if y is None else y)-sink*s)
# cliff face either side of the fall
nrm=np.array([.42,-.907]); tan=np.array([.907,.42])
import cliff as CLF
Yv=lambda x,z:map_coordinates(PR._h2,[(np.asarray(z)+320)/.3125-.5,(np.asarray(x)+320)/.3125-.5],order=1,mode='nearest')
_cut=[-46,-36,-27,-19,-12,-6,-1.6,2.6,8,15,23,32,43]
for i_,(t0,t1) in enumerate(zip(_cut[:-1],_cut[1:])):
    d_=min(abs(t0),abs(t1)) if t0*t1>0 else 0; pt_,o_,yw_=CLF.cliff(Yv,t0,t1,.20 if d_<6 else .27 if d_<16 else .36,float(D['topY']),float(D['poolY']),900+i_); model('cliff%d'%i_,pt_,maxd=1.6); place('cliff%d'%i_,o_[0],o_[2],yw_,y=0.)
# a few blocks that have come down
for t in np.r_[rng.uniform(-40,-3.5,11),rng.uniform(5,38,9)]:
    p=np.array(FALL)+tan*t; ds=np.linspace(-9,9,73); q=p[None]+nrm[None]*ds[:,None]; cd=S('cd',q[:,0],q[:,1]); e=q[np.argmin(np.abs(cd-.2))]; s=rng.uniform(.5,1.5); g=e-nrm*rng.uniform(1.9,3.4); 
    if S('ds',[g[0]],[g[1]])[0]>2.2: rk(g[0],g[1],s,.30)
# pool rim, stream banks, shore, woods
for k in range(26): a=rng.uniform(0,6.28); q=np.array(POOL)+np.array([np.cos(a)*1.12,np.sin(a)])*rng.uniform(6.6,9.4); (S('cd',[q[0]],[q[1]])[0]<-.5 and np.min(np.hypot(*(st-q).T))>1.9 and ok(*q,.9)) and rk(*q,rng.uniform(.35,1.2),.25)
BD_=np.load('build/bed.npz'); CR=BD_['crest']; BL=BD_['lev']
for ci_,(k,lv_) in enumerate(CR): # boulders wedged along every sill hold the little pools up
    k=int(k); 
    if k>int(D['mouth'])-14 or abs(k-int(D['iF']))<12: continue
    dv=unit(st[min(k+3,len(st)-1)]-st[max(k-3,0)]); nv=np.array([-dv[1],dv[0]]); w_=D['swid'][k]+.35; sk_=np.tan(.75*np.sin(k*.25/5.3+2*np.sin(k*.25/13.))); m_=int(rng.integers(4,8))
    for o_ in np.linspace(-1,1,m_)+rng.normal(0,.13,m_):
        q=st[k]+nv*o_*w_-dv*(o_*w_*sk_+rng.normal(.0,.28)); s_=rng.uniform(.26,.60)*(1.0 if abs(o_)<.6 else 1.35)*(1.25 if k<int(D['iF']) else 1.)
        if not(np.hypot(*(q-c))>4.2 and S('dp',[q[0]],[q[1]])[0]>.8): continue
        top_=(lv_+rng.uniform(-.10,.20)+(.12 if abs(o_)>.6 else 0)); rk(q[0],q[1],s_,0,top_-.50*s_); q2_=q+dv*rng.uniform(.10,.30)*(s_+.2); rk(q2_[0],q2_[1],s_*rng.uniform(1.0,1.25),0,top_-1.05*s_)
for k in range(D['iP']+30,int(D['mouth'])-6,5):
    for sg in(-1,1):
        if rng.random()<.62: q=st[k]+np.array([-(st[k+3]-st[k-3])[1],(st[k+3]-st[k-3])[0]])/np.linalg.norm(st[k+3]-st[k-3])*sg*(D['swid'][k]+rng.uniform(-.75,1.1)); ok(*q,1.3) and rk(*q,rng.uniform(.16,.72)**1.0,.22)
n=0
while n<120:
    q=rng.uniform(-160,90,2); dl=S('dl',[q[0]],[q[1]])[0]
    if -1.6<dl<2.6 and ok(*q,1.4): rk(*q,rng.uniform(.14,.7) if rng.random()<.85 else rng.uniform(.8,1.5),.25); n+=1
n=0
while n<230:
    q=rng.uniform(-300,300,2)
    if S('forest',[q[0]],[q[1]])[0]>rng.random()*1.2 and S('dl',[q[0]],[q[1]])[0]>3 and ok(*q,1.7): rk(*q,rng.uniform(.25,1.1) if rng.random()<.8 else rng.uniform(1.1,2.2),.24); n+=1
n=0
while n<70:
    q=rng.uniform(-290,290,2)
    if S('forest',[q[0]],[q[1]])[0]<.4 and S('dl',[q[0]],[q[1]])[0]>4 and S('dp',[q[0]],[q[1]])[0]<26 and ok(*q,1.6): rk(*q,rng.uniform(.25,.95),.26); n+=1
for s_ in((-203,-54,1.6),(-191,-70,1.3),(-201.5,-69,.9),(-190,-53,.7)): ok(s_[0],s_[1],.9) and rk(*s_,.25)
# stepping stones where the side path crosses below the pool
sp=D['spur']; dmin=np.array([np.min(np.hypot(*(st-p).T)) for p in sp]); far_=np.hypot(*(sp-np.array(BRIDGE)).T)>40; ci=int(np.argmin(np.where(far_,dmin,9))); cj=int(np.argmin(np.hypot(*(st-sp[ci]).T))); dd=unit(sp[ci+8]-sp[ci-8]); wst=WL(*st[cj],3,float(D['sW'][cj])); print('stepping stones',st[cj],wst)
for k in range(-3,4): q=st[cj]+dd*k*.78+rng.normal(0,.06,2); place('rockD',q[0],q[1],rng.uniform(0,6.28),.52+rng.uniform(-.04,.05),y=wst-.04,flat=1); FLOORS.append(dict(x=round(float(q[0]),3),z=round(float(q[1]),3),yaw=0.,hw=.52,hl=.52,y=round(wst+.17,3)))
model('fallen',[fallen()],ground=-.02,maxd=.7);model('stump',[stump()],ground=0.,maxd=.6)
for x_,z_,y_ in((-90,-118.5,.5),(112,-141,2.1),(20,-131,1.2),(-176,-108,.2),(158,-150,.9)): d=place('fallen',x_,z_,y_,rng.uniform(.85,1.15),dy=-.02); wall(d,dict(c=[0,.05],h=[2.35,.26],y=[-1,1]))
for x_,z_ in((-58,-124),(102,-60),(-140,-112),(68,-146),(24,152)): d=place('stump',x_,z_,rng.uniform(0,6),rng.uniform(.8,1.1)); rocks.append((x_,z_,.35))
model('fence',[fence()],maxd=.5)
def run(a,b,side,every=3.36):
    seg=lp[a:b]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(seg,axis=0).T))]; 
    for s_ in np.arange(1.7,L[-1]-1.7,every):
        f=lambda u:np.array([np.interp(u,L,seg[:,0]),np.interp(u,L,seg[:,1])]); p=f(s_);d=unit(f(s_+1.6)-f(s_-1.6)); q=p+np.array([-d[1],d[0]])*side; 
        if trk.query(q)[0]<1.0: continue
        h=Y(*(q+d*1.5)),Y(*(q-d*1.5)); w=place('fence',q[0],q[1],-np.arctan2(d[1],d[0]),y=(h[0]+h[1])/2); wall(w,dict(c=[0,0],h=[1.6,.08],y=[-.6,1.3]))
fi=lambda p:int(np.argmin(np.hypot(*(lp-np.array(p)).T))); run(fi((87,50)),fi((106,118)),2.0); run(fi((97,-44)),fi((90,-14)),-2.0); run(fi((60,163)),fi((30,168)),-2.3)
names=['湖边小屋','码头','花田','大橡树','篝火营地','凉亭','瀑布','木桥','白桦林']; G=dict(zip(range(9),[CABIN,(JET['x'],JET['z']),(104,96),OAK,CAMP,PAV,POOL,BRIDGE,(98,-86)]))
def sign(x_,z_,ks,nm):
    B=[]
    for k in ks: d=np.array(G[k])-[x_,z_]; B.append((k,float(np.arctan2(-d[1],d[0]))))
    model(nm,[signpost(B)],maxd=.4); d=place(nm,x_,z_,0.); rocks.append((x_,z_,.10))
sign(84.6,5.2,(0,1,2,7),'signA'); sign(90.3,-63.6,(7,6,0,8),'signB'); sign(24.2,-139.2,(6,5,7),'signC'); sign(-20.2,134.4,(4,3,5),'signD'); sign(-166.5,10,(5,1,4),'signE')
for k in(0,1,2): model('duck%d'%k,[duck(k)],maxd=.10)
model('oar',[oar()],maxd=.05); model('fish',[fish()],maxd=.05)
# small plants
FL_={}
ALL=np.array([[p['p'][0],p['p'][2],1.0*p['s']] for p in PROPS if p['m'] not in('fence','jetty','boat')]); rt=cKDTree(ALL[:,:2])
from scipy.ndimage import binary_dilation
_wetd=binary_dilation(PR._eta>-90,iterations=2)
def ffree(x,z,pd=.85):
    m=(S('dp',x,z)>pd)&(np.hypot(x-CABIN[0],z-CABIN[1])>7.2)&(np.hypot(x-CAMP[0],z-CAMP[1])>3)&(np.hypot(x-PAV[0],z-PAV[1])>4.2); d,i=rt.query(np.c_[x,z]); m&=d>ALL[i,2]*.95; j_=((np.asarray(z)+265.)/.15625).astype(int); i_=((np.asarray(x)+12.5)/.15625).astype(int); in_=(j_>3)&(j_<PR._eta.shape[0]-4)&(i_>3)&(i_<PR._eta.shape[1]-4); w_=np.zeros(len(m),bool); w_[in_]=_wetd[j_[in_],i_[in_]]; m&=~w_; return m
def sow(name,n,dens,pd=.85,s=(.8,1.25),region=300,cluster=None,box=None):
    if cluster is not None:
        m=n//cluster; cx=rng.uniform(-region,region,m*60);cz=rng.uniform(-region,region,m*60); k=rng.random(m*60)<dens(cx,cz); cx,cz=cx[k][:m],cz[k][:m]; x=np.repeat(cx,cluster)+rng.normal(0,1.1,len(cx)*cluster); z=np.repeat(cz,cluster)+rng.normal(0,1.1,len(cz)*cluster); k=(dens(x,z)>.05)&ffree(x,z,pd)
    else: M_=int(min(n*(60 if box is None else 30)*(8 if n<700 else 1),900000)); lo,hi=((-region,region),(-region,region)) if box is None else box; x=rng.uniform(*lo,M_);z=rng.uniform(*hi,M_); k=(rng.random(M_)<dens(x,z))&ffree(x,z,pd)
    x,z=x[k][:n],z[k][:n]; o=np.lexsort((np.floor(x/8),np.floor(z/8))); x,z=x[o],z[o]; a=np.zeros((len(x),4),'u2'); a[:,0]=np.round((x+320)/640*65535);a[:,1]=np.round((z+320)/640*65535); a[:,2]=np.round((rng.uniform(*s,len(x))-.3)/1.7*255); a[:,3]=rng.integers(0,65536,len(x)); FL_[name]=a; print('  %-10s %5d'%(name,len(x)))
nz=lambda x,z,f,s:fbm((x/f)[None],(z/f)[None],3,s)[0]
fl=lambda x,z:S('flowers',x,z); band=lambda x,z,f,s,a:np.clip((nz(x,z,f,s)+a)*4,0,1); mb=((35,170),(20,235)); lite=lambda x,z:.045*(1-S('forest',x,z))*S('grass',x,z)*(S('dl',x,z)>6)*(S('slope',x,z)<.5)
sow('poppy',4200,lambda x,z:fl(x,z)*band(x,z,17,1,.05)+lite(x,z)*.2,box=mb); sow('daisy',5200,lambda x,z:fl(x,z)*band(x,z,13,2,.12)+lite(x,z),box=((-250,250),(-120,240))); sow('cornflower',4000,lambda x,z:fl(x,z)*band(x,z,15,3,.06),box=mb); sow('lupine',1500,lambda x,z:fl(x,z)*band(x,z,14,4,-.10)+.012*np.clip(1-np.abs(S('forest',x,z)-.4)*3,0,1)*(S('dp',x,z)<14),box=((-60,190),(-60,240)),s=(.75,1.2)); sow('buttercup',4000,lambda x,z:fl(x,z)*band(x,z,12,5,.06)+lite(x,z)*1.2,box=((-250,250),(-120,240)))
fo=lambda x,z:S('forest',x,z); near=lambda x,z:np.exp(-S('dp',x,z)/16)
sow('fern',2600,lambda x,z:fo(x,z)*near(x,z)*np.clip(.35+nz(x,z,9,6)*1.6,0,1),1.2,(.75,1.35)); sow('bluebell',3000,lambda x,z:fo(x,z)*np.clip((S('birch',x,z)+S('leaf',x,z))*1.4-.4,0,1)*near(x,z)*np.clip(.3+nz(x,z,10,7)*2.4,0,1),1.0); sow('foxglove',300,lambda x,z:np.clip(1-np.abs(fo(x,z)-.45)*2.4,0,1)*near(x,z)*np.clip(nz(x,z,20,8)*3,0,1),1.3,(.8,1.15)); sow('shrooms',260,lambda x,z:fo(x,z)*near(x,z),1.0,(.8,1.5))
sow('tuft',6500,lambda x,z:S('grass',x,z)*(.10+.5*np.exp(-np.abs(S('dl',x,z)-3)/2.5)+.35*np.exp(-np.abs(S('dp',x,z)-1.5)/.7))*(S('dl',x,z)>.8),.95,(.6,1.25)); sow('heath',420,lambda x,z:.9*np.exp(-(np.hypot(x-CABIN[0],z-CABIN[1])/15)**2)+.8*np.exp(-(np.hypot(x-PAV[0],z-PAV[1])/13)**2)+.05*lite(x,z),1.1,(.8,1.3),box=((-215,120),(-80,15)))
shore=lambda x,z:np.exp(-np.abs(S('dl',x,z)+1.2)/1.0); reedz=lambda x,z:np.clip(S('marsh',x,z)*2+gz(x,z,(-140,52),16,24)+gz(x,z,(-75,-50),22,10)+gz(x,z,(22,96),20,10)+gz(x,z,(-90,-6),14,12)*.6,0,1)
gz=lambda x,z,c_,a,b:np.exp(-.5*(((x-c_[0])/a)**2+((z-c_[1])/b)**2)); sow('reed',620,lambda x,z:shore(x,z)*reedz(x,z),1.2,(.75,1.2),box=((-170,60),(-70,130)))
sow('lily',230,lambda x,z:np.clip(1-np.abs(S('dl',x,z)+6.5)/4.5,0,1)*reedz(x,z)+.25*np.clip(1-np.abs(S('dl',x,z)+5)/3,0,1)*gz(x,z,(44,-22),14,12),1.0,(.9,1.6),box=((-165,62),(-65,125)))
for n,f in FLORA.items():
    for v in range(2 if n not in('fern','lily','tuft') else 2):
        L=[]
        for l in(0,1): M=Fl(1); M.trace=False; f(np.random.default_rng(5+v*7),M,l); L.append(fixwind(M.done()))
        MODELS.append(dict(name=n+'_%d'%v,lods=L,extra=dict(flora=n)))
# trunks and rocks that stop the walker
kinds=P0['kinds']; TR={k:pickle.load(open(f'build/t_{k}.pkl','rb'))['trunk'] for k in kinds}; cyl=[[round(float(t[1]),2),round(float(t[3]),2),round(float(max(.12,TR[kinds[int(t[0])]]*t[4]*1.05)) if kinds[int(t[0])]!='sapling' and 'bush' not in kinds[int(t[0])] else .62*float(t[4]) if 'bush' not in kinds[int(t[0])] else (.88 if kinds[int(t[0])]=='bush' else .72)*float(t[4]),2)] for t in trees]+[[round(float(x),2),round(float(z),2),round(float(s*.86),2)] for x,z,s in rocks if s>.42 or s==.10]
BD,meta=T.pack(); poi=[dict(n='湖边小屋',x=80.5,z=-7,yaw=84,pitch=4),dict(n='码头',x=float(world(J,(0,0,17.5))[0]),z=float(world(J,(0,0,17.5))[2]),yaw=round(float(np.degrees(np.pi-jy)),1),pitch=1),dict(n='花田',x=103.5,z=86,yaw=196,pitch=-3),dict(n='大橡树',x=59,z=160,yaw=122,pitch=8),dict(n='篝火营地',x=-24.5,z=127.5,yaw=-40,pitch=-3),dict(n='湖西柳岸',x=-155,z=62,yaw=40,pitch=3),dict(n='凉亭',x=-211,z=-52,yaw=54,pitch=4),dict(n='松林小路',x=-60,z=-124,yaw=85,pitch=3),dict(n='瀑布',x=146,z=-173.5,yaw=50,pitch=10),dict(n='木桥',x=48.5,z=-116.5,yaw=140,pitch=-5),dict(n='白桦林',x=96,z=-76,yaw=20,pitch=4)]
json.dump(dict(props=PROPS,bvh=meta,lights=LIGHTS,floors=FLOORS,walls=[w for w in WALLS],seats=SEATS,smoke=SMOKE,fires=FIRES,poi=poi,signs=names,jet=JET,fall=dict(p=[float(FALL[0]),float(D['topY']),float(FALL[1])],pool=[float(POOL[0]),float(D['poolY']),float(POOL[1])],n=(-nrm).tolist())),open('build/extra.json','w'),ensure_ascii=False)
pickle.dump(MODELS,open('build/props.pkl','wb')); P0['flora']=FL_; P0['extra']=dict(cyl=np.array(cyl,'f4'),bvh=BD); pickle.dump(P0,open('build/place2.pkl','wb')); print('props',len(PROPS),'rocks',len(rocks))
