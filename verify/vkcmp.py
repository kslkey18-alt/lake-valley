"""vkcmp.py out.jpg ref.png new.ppm [ref new ...]: side by side with the difference (x4), and numbers"""
import sys,numpy as np
from PIL import Image
o=sys.argv[1];P=sys.argv[2:];rows=[]
for a,b in zip(P[::2],P[1::2]):
    A=np.asarray(Image.open(a).convert('RGB'),float);B=np.asarray(Image.open(b).convert('RGB'),float);d=np.abs(A-B);from scipy.ndimage import uniform_filter
    s=np.abs(uniform_filter(A,(8,8,0))-uniform_filter(B,(8,8,0)));print(f'{b}: mean {d.mean():.2f}  smooth mean {s.mean():.2f}  smooth p99 {np.percentile(s,99):.1f}  bright {A.mean():.1f}/{B.mean():.1f}');rows.append(np.concatenate([A,B,np.clip(d*4,0,255)],1))
Image.fromarray(np.concatenate(rows,0).astype('u1')).save(o,quality=90)
