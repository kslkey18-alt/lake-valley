#!/bin/sh
# multi.sh out.png "args" "args" ... : several views side by side
out=$1; shift; i=0; rm -f shots/_m*.png; for a in "$@"; do echo "shots/_m$i.png $a"; i=$((i+1)); done | xargs -P4 -L1 node verify/view.mjs
python3 - "$out" <<'P'
import sys,glob
sys.path.insert(0,'/home/user/venv/lib/python3.13/site-packages')
from PIL import Image
f=sorted(glob.glob('shots/_m*.png'),key=lambda s:int(s.split('_m')[1][:-4])); I=[Image.open(x) for x in f]; h=max(i.height for i in I); w=sum(i.width for i in I)+4*(len(I)-1); o=Image.new('RGB',(w,h)); x=0
for i in I: o.paste(i,(x,0)); x+=i.width+4
o.save(sys.argv[1])
P
