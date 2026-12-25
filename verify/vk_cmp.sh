#!/bin/sh
# vk_cmp.sh out.jpg w h frames mode "spec" ... : the same view from the web engine and from the native one, side by side; mode: "" or hw
cd "$(dirname "$0")/.."; out=$1; w=$2; h=$3; n=$4; mode=$5; shift 5; D=${D:-build/cmp}; mkdir -p $D; rm -f $D/*; i=0; args=""
for s in "$@"; do node verify/vk_msg.mjs $D/$i.bin $w $h $n "$s" $D/$i-gl.png > $D/$i.log 2>&1 & args="$args $D/$i.bin=$D/$i-vk.ppm"; i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait
VK_ICD_FILENAMES=$(ls /usr/share/vulkan/icd.d/lvp*.json | head -1) timeout ${T:-100} ./build/vktest $mode $args 2>&1 | tail -${TL:-12}
/home/user/venv/bin/python - "$out" $i $D <<'P'
import sys,os,numpy as np
from PIL import Image
R=[]
for k in range(int(sys.argv[2])):
    a=f'{sys.argv[3]}/{k}-gl.png';b=f'{sys.argv[3]}/{k}-vk.ppm'
    if not(os.path.exists(a) and os.path.exists(b)): print(k,'missing',open(f'{sys.argv[3]}/{k}.log').read()[-300:]); continue
    A=Image.open(a).convert('RGB');B=Image.open(b).convert('RGB');x,y=np.asarray(A,float),np.asarray(B,float);print(k,'mean',x.mean().round(1),y.mean().round(1),'psnr %.1f'%(10*np.log10(65025/max(1e-6,((x-y)**2).mean()))));o=Image.new('RGB',(A.width*2+4,A.height));o.paste(A,(0,0));o.paste(B,(A.width+4,0));R.append(o)
if R: o=Image.new('RGB',(R[0].width,sum(r.height+4 for r in R))); y=0
for r in R: o.paste(r,(0,y)); y+=r.height+4
if R: o.save(sys.argv[1],quality=90)
P
