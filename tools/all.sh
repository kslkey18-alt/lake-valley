#!/bin/sh
. /home/user/venv/bin/activate
# models and light copies -> pack -> billboards -> pack
timeout 110 python -u tools/assemble.py > /tmp/as.log 2>&1 || tail -5 /tmp/as.log
python tools/pack.py > /tmp/pk.log 2>&1 && node verify/bake_imp.mjs && python tools/pack.py | tail -1
