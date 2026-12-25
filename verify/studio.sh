#!/bin/sh
# studio.sh out.jpg cols w h views : contact sheet of build/quick.*
rm -f shots/q_*.png; for p in 0 1 2 3; do node verify/studio.mjs $3 $4 $p 4 "$5" & done; wait
/home/user/venv/bin/python - "$1" "$2" <<'P'
import sys,glob
from PIL import Image
f=sorted(glob.glob('shots/q_*.png')); I=[Image.open(x) for x in f]; c=int(sys.argv[2]); w,h=I[0].size; r=-(-len(I)//c); o=Image.new('RGB',(c*(w+3),r*(h+3)))
for i,m in enumerate(I): o.paste(m,(i%c*(w+3),i//c*(h+3)))
o.save(sys.argv[1],quality=92)
P
