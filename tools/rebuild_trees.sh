#!/bin/sh
. /home/user/venv/bin/activate
# regrow the named trees (all by default) in parallel, then place and repaint billboards
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
K="${*:-oak maple beech birch birch2 cherry willow spruce spruce2 sapling pine bush bush2}"
echo $K | tr ' ' '\n' | xargs -P4 -I{} sh -c 'timeout 100 python tools/trees.py {} 2>&1 | tail -1'
