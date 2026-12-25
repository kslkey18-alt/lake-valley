"""Packs everything the page loads into data/ : deflated arrays as base64 text in .json files (plain .bin files would not reach visitors on a public link), plus image sheets."""
import numpy as np, json, zlib, base64, pickle, os, glob, io
from PIL import Image
OUTD='data'; os.makedirs(OUTD,exist_ok=True); man={}
class Bin:
    def __init__(s,name): s.name=name; s.b=io.BytesIO(); s.items={}
    def add(s,key,a,**kw):
        a=np.ascontiguousarray(a); off=s.b.tell(); s.b.write(a.tobytes()); pad=(-s.b.tell())%8; s.b.write(b'\0'*pad); s.items[key]=dict(o=off,n=int(a.size),t=a.dtype.str[1:],s=list(a.shape),**kw)
    def save(s):
        raw=s.b.getvalue(); z=b'["'+base64.b64encode(zlib.compress(raw,9))+b'"]'; open(f'{OUTD}/{s.name}.json','wb').write(z); man[s.name]=dict(size=len(z),raw=len(raw),items=s.items); print('%-9s %6.2f MB -> %5.2f MB'%(s.name,len(raw)/1e6,len(z)/1e6))
def d16(q): # left-predicted 16 bit heights, bytes split
    q=q.astype('i4'); d=np.diff(q,axis=1,prepend=0); d[1:,0]=np.diff(q[:,0]); d=(d&0xffff).astype('u2'); return np.stack([(d&255).astype('u1'),(d>>8).astype('u1')])
def d8(a): return np.diff(a.astype('i2'),axis=1,prepend=0).astype('u1')
u8=lambda x:np.clip(np.round(np.asarray(x)*255),0,255).astype('u1')
def terrain():
    T=np.load('build/terrain.npz'); B=Bin('terrain'); h=T['h']; hO=T['hO']; lo,hi=-12.,130.
    B.add('core',d16(np.round((h-lo)/(hi-lo)*65535)),lo=lo,hi=hi); a,b=float(hO.min())-1,float(hO.max())+1; B.add('outer',d16(np.round((hO-a)/(b-a)*65535)),lo=a,hi=b)
    T=dict(T); 
    if os.path.exists('build/extra.json'):
        X=json.load(open('build/extra.json')); ac=(np.arange(1024)+.5)*.625-320; GX,GZ=np.meshgrid(ac,ac); from noise import ss
        def clear(x,z,yaw,hw,hl,soft,dirt=0):
            dx,dz=GX-x,GZ-z; c,s=np.cos(yaw),np.sin(yaw); a,b=np.abs(c*dx-s*dz)-hw,np.abs(s*dx+c*dz)-hl; d=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0); k=ss(soft,0,d); T['grass']=T['grass']*(1-k); T['path']=np.maximum(T['path'],k*dirt)*1.; T['litter']=T['litter']*(1-k); T['flowers']=T['flowers']*(1-k)
        for f in X['floors']: clear(f['x'],f['z'],f['yaw'],f['hw'],f['hl'],1.0,.75 if f['hw']>3 or 'ramp' in f else 0)
        clear(-30,121,0,1.6,1.6,1.8,.8); clear(67.4,165.6,.5,1.05,1.05,.7,0); clear(98,-8,0,6.2,8.5,5.0,0) if False else None; clear(X['floors'][0]['x'],X['floors'][0]['z'],0,4.4,4.6,1.6,.55)
    f=lambda k:d8(u8(T[k])); B.add('m0',np.stack([f('path'),f('pebble'),f('rock'),f('litter')])); B.add('m1',np.stack([f('flowers'),f('grass'),f('wet'),f('marsh')]))
    from noise import fbm, worley; v,u=np.meshgrid((np.arange(256)+.5)/256,(np.arange(256)+.5)/256,indexing='ij'); nz=[]
    for k,(f0,o) in enumerate(((4,6),(8,5),(8,5),(8,5))): a=fbm(u*f0,v*f0,o,300+k,2.,.5,f0); r=np.argsort(np.argsort(a.ravel())).reshape(a.shape)/65535.; nz.append(u8(.5+(a/a.std()*.17)*.6+(r-.5)*.4 if k<2 else .5+a/a.std()*.2))
    B.add('noise',np.stack(nz)); B.save()
    P={k:np.round(T[k][::4],2).tolist() for k in('loop','spur','jp','cp')}; i=slice(0,None,2); P['stream']=np.round(np.c_[T['stream'],T['sW'],T['swid']][i],3).tolist(); 
    for k in('yc','yp','ycamp','poolY','topY'): P[k]=round(float(T[k]),3)
    P['iF']=int(T['iF'])//2;P['iP']=int(T['iP'])//2;P['mouth']=int(T['mouth'])//2; man['layout']=P
def water():
    W=np.load('build/water.npz'); F=np.load('build/fall.npz'); B=Bin('water'); e=W['eta']; q=np.where(e<-5,0,np.round((e+1)/54*65534)+1); B.add('eta',d16(q),lo=-1.,hi=53.); r=np.round(W['res']*400).astype('i4'); B.add('res',np.stack([(np.diff(r,axis=1,prepend=0)&255).astype('u1'),((np.diff(r,axis=1,prepend=0)>>8)&255).astype('u1')]),k=1/400); B.add('flow',np.stack([d8(f) for f in W['flow']]))
    B.add('fall',F['p'].astype('f4')); B.add('land',F['land']); B.add('flux',F['flux']); B.save(); man['brook']=dict(x0=float(W['x0']),z0=float(W['z0']),d=.3125,nx=int(e.shape[1]),nz=int(e.shape[0]),nu=int(F['p'].shape[1]),nt=int(F['p'].shape[0]),dt=float(F['dt']),mid=np.round(F['mid'],3).tolist(),land=np.round(F['centre'],3).tolist())
def sheet(a,name,q,fmt):
    im=Image.fromarray(u8(a)); 
    if fmt=='webp': im.save(f'{OUTD}/{name}.webp',quality=q,method=6)
    else: im.save(f'{OUTD}/{name}.jpg',quality=q,subsampling=0,optimize=True)
    f=f'{OUTD}/{name}.{fmt}'; man.setdefault('img',{})[name]=dict(f=f'{name}.{fmt}',w=im.width,h=im.height,size=os.path.getsize(f)); print('%-9s %5.2f MB'%(name,os.path.getsize(f)/1e6))
def sheets():
    BIGN=['turf','litter','dirt','pebble','rock','moss','bark_oak','bark_birch','bark_pine','beam','endgrain','stone','plank','log','board','shake']; SMALLN=['linen','wool','iron','glaze','leather','pages','rope','paint','mortar','paper','feather']
    for k in range(4):
        R=[np.load('build/g_%s.npz'%n) for n in BIGN[k*4:k*4+4]]; sheet(np.concatenate([r['A'] for r in R]),'ground%d_a'%k,82,'webp'); sheet(np.concatenate([r['N'] for r in R]),'ground%d_n'%k,76,'jpg')
    R=[np.load('build/g_%s.npz'%n) for n in SMALLN]; sheet(np.concatenate([r['A'] for r in R]),'craft_a',84,'webp'); sheet(np.concatenate([r['N'] for r in R]),'craft_n',80,'jpg')
    F=np.load('build/foliage.npz'); sheet(F['A'],'foliage_a',86,'webp'); sheet(F['N'],'foliage_n',86,'jpg')
    F=np.load('build/leaves.npz'); G=lambda a:(lambda l,g:np.clip(a+(l+(a-l)*.80+np.array([.025,-.012,0])-a)*g,0,1))(a.mean(-1,keepdims=True),np.clip((a[...,1:2]-np.maximum(a[...,:1],a[...,2:]))*3,0,1)); sheet(np.concatenate([G(a) if i<12 else a for i,a in enumerate(F['A'])]),'leaf_a',86,'webp'); sheet(np.concatenate(F['N']),'leaf_n',86,'jpg')
def twigs(tr):
    import twigs as TW; V,I,tab=TW.pack(); B=Bin('twigs'); B.add('v',V.T); B.add('i',(np.diff(I.astype('i8'),prepend=0)&0xffff).astype('u2').view('u1').reshape(-1,2).T); man['twig']=tab
    for t in tr:
        c=t['cards'].copy(); c[:,11]-=16; q=np.concatenate([c[:,:3]/32,c[:,3:9]/1.,c[:,9:11]/2,c[:,11:12]/64,c[:,12:14]/2,c[:,14:15],c[:,15:18]/2,c[:,18:19],c[:,19:22],c[:,22:24]],1); B.add('c/'+t['name'],np.round(np.clip(q,-1,1)*32767).astype('<i2').view('u1').reshape(len(q),-1,2).transpose(2,1,0))
    B.save()
def impostors():
    if not os.path.exists('build/imp.bin'): return
    from raster import dilate
    a=np.fromfile('build/imp.bin','f4').reshape(2,2048,2048,3); A,N=a[0],a[1]; c=N[...,2]; from scipy.ndimage import uniform_filter
    def fill(im,c):
        w=(c>.30).astype('f4'); s=im*w[...,None]
        for k in (3,3,3,5,9,17):
            ws=uniform_filter(w,k); q=np.stack([uniform_filter(s[...,i],k) for i in range(im.shape[-1])],-1); m=(w==0)&(ws>1e-5); s[m]=q[m]/ws[m][:,None]; w[m]=1
        s[w==0]=s[w==1].mean(0); return s
    lin=fill(A,c); srgb=np.where(lin<.0031308,lin*12.92,1.055*np.clip(lin,1e-6,1)**(1/2.4)-.055); n=fill(N[...,:2],c); sheet(srgb,'imp_a',84,'webp'); sheet(np.dstack([n,c]),'imp_n',84,'jpg'); man['imp']=json.load(open('build/imp.json'))
def enc(m,ctr,scl):
    m={k:(np.nan_to_num(v,nan=.6) if v.dtype.kind=='f' else v) for k,v in m.items()}; n=len(m['v']); o=np.zeros(n,dtype=[('p','<i2',4),('n','i1',4),('t','<i2',2),('c','u1',4)]); o['p'][:,:3]=np.round(np.clip((m['v']-ctr)/scl,-1,1)*32767); o['p'][:,3]=np.round(np.clip(m['a'],0,1)*32767); o['n'][:,:3]=np.round(np.clip(m['n'],-1,1)*127); o['n'][:,3]=np.round(np.clip(m['w'],0,1)*127); o['t']=np.round(np.clip(m['t'],-31.9,31.9)*1024); o['c'][:,:3]=np.clip(np.round(m['c']/1.6*255),0,255); o['c'][:,3]=m['m']; return o
BVH=None
def models(M):
    """M: list of dict(name, lods=[mesh..], ...)"""
    from optimise import optimise
    B=Bin('models'); out=[]
    for d in M:
        v=np.concatenate([l['v'] for l in d['lods']]); lo,hi=v.min(0),v.max(0); c=(lo+hi)/2; s=float(np.max(hi-lo)/2)+1e-4; L=[]
        for i,l in enumerate(d['lods']):
            l=optimise(l); e=enc(l,c,s); B.add(f"{d['name']}/{i}/v",np.frombuffer(e.tobytes(),'u1').reshape(-1,20).T); f=l['f'].astype('i8').ravel(); assert f.max()<65535,(d['name'],f.max()); 
            B.add(f"{d['name']}/{i}/f",(np.diff(f,prepend=0)&0xffff).astype('u2').view('u1').reshape(-1,2).T); L.append([len(l['v']),len(f)])
        out.append(dict(name=d['name'],c=np.round(c,4).tolist(),s=round(s,5),lo=np.round(lo,3).tolist(),hi=np.round(hi,3).tolist(),L=L,**d.get('extra',{})))
    if BVH is not None: B.add('bvh',BVH.ravel())
    B.save(); man['mesh']=out
def volumes(V):
    """pack opacity volumes side by side into one 3D texture"""
    W=128; ymax=max(v['L'].shape[1] for v in V); order=sorted(range(len(V)),key=lambda i:-V[i]['L'].shape[2]); x=z=row=0; pos={}
    for i in order:
        a,_,c=V[i]['L'].shape; a+=2;c+=2
        if x+a>W: x=0; z+=row; row=0
        pos[i]=(x+1,z+1); x+=a; row=max(row,c)
    Z=z+row; Z+=(-Z)%4; Y=ymax+2; Y+=(-Y)%4; t=np.zeros((Z,Y,W,2),'u1'); meta=[]
    for i,v in enumerate(V):
        a,b,c=v['L'].shape; x,z=pos[i]; q=np.stack([np.sqrt(np.clip(v['L']/4.,0,1)),np.sqrt(np.clip(v['W']/40.,0,1))],-1); t[z:z+c,1:1+b,x:x+a]=u8(q).transpose(2,1,0,3); meta.append(dict(name=v['name'],o=[x,1,z],n=[a,b,c],lo=np.round(v['lo'],4).tolist(),vs=v['vs'],trunk=round(v['trunk'],3)))
    B=Bin('volumes'); B.add('v',np.stack([t[...,0],t[...,1]])); B.save(); man['vol']=dict(size=[W,Y,Z],p=meta); print('volume texture',W,Y,Z)
if __name__=='__main__':
    terrain(); water(); sheets(); impostors(); P=pickle.load(open('build/place2.pkl' if os.path.exists('build/place2.pkl') else 'build/place.pkl','rb')); tr=[pickle.load(open(f'build/t_{k}.pkl','rb')) for k in P['kinds']]; M=[dict(name=t['name'],lods=[t['lod0'],t['lod1']],extra=dict(tree=1)) for t in tr]
    if os.path.exists('build/props.pkl'): M+=pickle.load(open('build/props.pkl','rb'))
    BVH=P.get('extra',{}).get('bvh'); models(M); volumes(tr); twigs(tr); B=Bin('place'); B.add('trees',P['trees']); B.add('far',P['far'])
    for k,v in P.get('flora',{}).items(): v=v.astype('u2'); B.add('f/'+k,np.stack([(v[:,i]&255).astype('u1') for i in range(4)]+[(v[:,i]>>8).astype('u1') for i in range(4)]))
    for k,v in P.get('extra',{}).items():
        if k!='bvh': B.add(k,v)
    B.save(); man['kinds']=P['kinds']
    if os.path.exists('build/extra.json'): man.update(json.load(open('build/extra.json')))
    json.dump(man,open(f'{OUTD}/manifest.json','w'),separators=(',',':')); print('total %.2f MB'%(sum(os.path.getsize(f) for f in glob.glob(OUTD+'/*'))/1e6))
