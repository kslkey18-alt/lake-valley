#!/bin/sh
# ui.sh W H out.png names... : typeset saved pages side by side
. /home/user/venv/bin/activate; W=$1; H=$2; O=$3; shift 3
for f in "$@"; do rm -f /tmp/$f.png; python verify/layout.py $W $H /tmp/$f >/tmp/$f.log 2>&1 & done; wait
python - $O "$@" <<'P'
import sys
from PIL import Image
I=[Image.open(f'/tmp/{i}.png').convert('RGB') for i in sys.argv[2:]];w,h=I[0].size;o=Image.new('RGB',((w+4)*len(I),h))
for i,m in enumerate(I):o.paste(m,(i*(w+4),0))
o.save(sys.argv[1])
P
