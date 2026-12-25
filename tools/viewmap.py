import numpy as np; from PIL import Image, ImageDraw
import sys; sys.path.insert(0,'tools'); from layout import *
d=np.load('build/terrain.npz'); h=d['h']
def shade(h,cell):
    gy,gx=np.gradient(h,cell); n=np.stack([-gx,-gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); L=np.array([-.6,-.45,.66]); return np.clip(n@L,0,1)
s=shade(h,CORE/CN); c=np.zeros(h.shape+(3,)); c[:]=(.42,.55,.25)
def mix(m,col): c[:]=c*(1-m[...,None])+np.array(col)*m[...,None]
mix(d['litter'],(.30,.26,.14)); mix(d['pine']*.0+np.clip((d['pine']-.3)*2,0,1)*d['forest']*.6,(.10,.25,.14)); mix(np.clip((d['birch']-.3)*2,0,1)*d['forest']*.6,(.65,.70,.30)); mix(d['flowers'],(.85,.45,.55)); mix(d['pebble'],(.65,.6,.5)); mix(d['rock'],(.45,.45,.47)); mix(d['path'],(.75,.6,.4))
mix((h<0)*(d['dl']<3)*.85,(.12,.35,.5)); mix(d['marsh']*.5,(.2,.6,.5)); c*=(.35+.9*s[...,None])
im=Image.fromarray((np.clip(c,0,1)*255).astype('u1')); D=ImageDraw.Draw(im)
for n,p in dict(CABIN=CABIN,PAV=PAV,OAK=OAK,BRIDGE=BRIDGE,FALL=FALL,POOL=POOL,CAMP=CAMP,JETTY=JETTY).items():
    x,y=[(v+320)/.625 for v in p]; D.ellipse((x-4,y-4,x+4,y+4),outline='red'); D.text((x+6,y-6),n,fill='white')
im.save('shots/map.png')
hO=d['hO']; s=shade(hO,5.); c=s[...,None]*np.array([.6,.65,.55])*1.2; k=(hO>330)[...,None]; c=np.where(k,s[...,None]*1.1,c); Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save('shots/outer.png')
print(hO.max())
