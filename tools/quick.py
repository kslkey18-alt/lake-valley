"""python tools/quick.py expr ... : builds parts and leaves them for verify/studio.mjs to look at one by one. An expr is python over homeware/props/cabin names."""
import sys, json, numpy as np
from props import *; from homeware import *; import cabin as CB
from pack import enc; from optimise import optimise
def dump(items,out='build/quick'):
    man=[]; blob=b''
    for n,p in items:
        m=fixwind(p.done()); m=bake_ao(m,0.,.5,64); v=m['v']; lo,hi=v.min(0),v.max(0); c=(lo+hi)/2; s=float(np.max(hi-lo)/2)+1e-4; m=optimise(m); e=enc(m,c,s).tobytes(); f=m['f'].astype('u2').tobytes(); man.append(dict(name=n,c=c.tolist(),s=s,lo=lo.tolist(),hi=hi.tolist(),v=[len(blob),len(e)],f=[len(blob)+len(e),len(f)],tris=len(m['f']))); blob+=e+f; blob+=b'\0'*((-len(blob))%4)
    open(out+'.bin','wb').write(blob); json.dump(man,open(out+'.json','w'))
if __name__=='__main__': dump([(a,eval(a)) for a in sys.argv[1:]])
