#!/bin/sh
# tour.sh out.jpg cols frames w h "spec" ... : contact sheet of many views, four loads side by side
out=$1; cols=$2; n=$3; w=$4; h=$5; shift 5; rm -f shots/t_*.png
for p in 0 1 2 3; do node verify/tour.mjs $p 4 $n $w $h "$@" & done; wait
/home/user/venv/bin/python - "$out" "$cols" <<'P'
import sys,glob
from PIL import Image
f=sorted(glob.glob('shots/t_*.png'),key=lambda s:int(s.split('t_')[1][:-4])); I=[Image.open(x) for x in f]; c=int(sys.argv[2]); w,h=I[0].size; r=-(-len(I)//c); o=Image.new('RGB',(c*(w+4),r*(h+4)))
for i,m in enumerate(I): o.paste(m,(i%c*(w+4),i//c*(h+4)))
o.save(sys.argv[1],quality=92)
P
