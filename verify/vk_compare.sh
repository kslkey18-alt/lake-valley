#!/bin/sh
# vk_compare.sh part : six views through WebGL, Vulkan and Vulkan with ray tracing hardware
cd "$(dirname "$0")/.."; P=${1:-a}; T=/tmp/vkc$P; mkdir -p $T; i=0
if [ $P = a ]; then set -- "10,1.0,20,0,0 row=10,30,-1.35,.12 weather=clear hour=16.6" "88,1.65,40,-60,-4 weather=snow hour=11 sn=.6" "湖边小屋 weather=clear hour=20.6" "松林小路 weather=rain hour=14" "瀑布 weather=clear hour=11 season=autumn" "53.2,3.2,22.6,0,-38 weather=clear hour=11"
else set -- "篝火营地 weather=clear hour=21.5" "码头 weather=mist hour=6.6" "凉亭 weather=clear hour=18.3" "花田 weather=storm hour=15" "97.5,1.7,-8,200,-6 floor=5.48 weather=clear hour=9" "20,1.65,96,20,-14 weather=clear hour=10 rt=0"; fi
for s in "$@"; do node verify/vk_msg.mjs $T/$i.bin 300 400 6 "$s" $T/$i.png > $T/$i.log 2>&1 & i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait
A=""; B=""; for k in 0 1 2 3 4 5; do A="$A $T/$k.bin=$T/s$k.ppm"; B="$B $T/$k.bin=$T/h$k.ppm"; done
./build/vktest check $A 2> $T/s.log & ./build/vktest check hw $B 2> $T/h.log & wait; grep -h "errors [1-9]\|check\]" $T/s.log $T/h.log | cut -c1-500 | head
. /home/user/venv/bin/activate; C=""; D=""; for k in 0 1 2 3 4 5; do C="$C $T/$k.png $T/s$k.ppm"; D="$D $T/$k.png $T/h$k.ppm"; done; python verify/vkcmp.py $T/s.jpg $C; python verify/vkcmp.py $T/h.jpg $D
