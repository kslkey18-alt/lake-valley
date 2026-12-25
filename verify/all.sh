#!/bin/sh
# every automatic check, two batches so that the software GPU is not overloaded; results in verify/results.txt
cd "$(dirname "$0")/.."; T=$(mktemp -d); run(){ n=$1; shift; timeout 115 "$@" >"$T/$n" 2>&1; echo "退出码 $?" >>"$T/$n"; }
run 10 node verify/t_play.mjs lake & run 11 node verify/t_play.mjs photo & run 12 node verify/t_play.mjs snow & run 13 node verify/row.mjs & wait
run 1 node verify/t_play.mjs touch & run 2 node verify/t_play.mjs panels & run 3 node verify/t_play.mjs cycle & run 4 node verify/t_play.mjs other & wait
run 5 node verify/walk.mjs trail & run 6 node verify/walk.mjs auto & run 7 node verify/walk.mjs random & run 8 node verify/walk.mjs places & wait; run 9 node verify/sound.mjs
{ echo "湖边山谷 自动检查 $(date -u +%F\ %H:%M) UTC（软件显卡 + jsdom，不是真手机、真浏览器）"; for i in 1:手势 2:面板 3:天气自动变化 4:键盘与异常 5:步道 6:自动漫步 7:乱走 8:落点与座位 9:声音 10:小船 11:拍照 12:积雪与湿地 13:划船碰撞; do echo; echo "== ${i#*:}"; cat "$T/${i%%:*}"; done; } > verify/results.txt; grep -c "^ok" verify/results.txt; grep "FAIL\|退出码 [1-9]\|Error" verify/results.txt
