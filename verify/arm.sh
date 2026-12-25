#!/bin/sh
# arm.sh msg.bin : runs the phone's libvalley.so itself on an emulated ARM processor, with a Vulkan that draws nothing
set -e; cd "$(dirname "$0")/.."; O=build/arm/run; J=/usr/lib/jvm/java-21-openjdk-amd64/include; S=/usr/aarch64-linux-gnu; mkdir -p $O; L=build/arm/lib/arm64-v8a/libvalley.so
CC="aarch64-linux-gnu-gcc -w"
IN=$(grep -o "^[A-Za-z]*Result vk[A-Za-z0-9]*\|^void vk[A-Za-z0-9]*\|^PFN_vkVoidFunction vk[A-Za-z0-9]*\|MK(vk[A-Za-z0-9]*\| VkResult vk[A-Za-z0-9]*\|;VkResult vk[A-Za-z0-9]*" verify/arm/nullvk.c | grep -o "vk[A-Z][A-Za-z0-9]*" | sort -u)
{ printf '#define NOPS '; for f in $(llvm-nm -D $L | awk '$1=="U"&&/ vk/{print $2}'); do echo "$IN" | grep -qx "$f" || printf 'long %s_n(void)__asm__("%s");long %s_n(void){return 0;} ' $f $f $f; done; echo; } > $O/names.h
$CC -fPIC -shared -I$O -Ibuild/arm/inc -o $O/libvulkan.so verify/arm/nullvk.c -lc; for s in "log __android_log_print" "android ANativeWindow_fromSurface ANativeWindow_release"; do :; done
echo '#include <stdarg.h>
#include <stdio.h>
int __android_log_print(int p,const char*t,const char*f,...){va_list v;va_start(v,f);printf("     [log] ");vprintf(f,v);puts("");va_end(v);return 0;}' > $O/log.c; echo 'void*ANativeWindow_fromSurface(void*e,void*s){return s;}void ANativeWindow_release(void*w){}' > $O/android.c
$CC -fPIC -shared -o $O/liblog.so $O/log.c; $CC -fPIC -shared -o $O/libandroid.so $O/android.c; ln -sfn $S/lib/libc.so.6 $O/libc.so; ln -sfn $S/lib/libm.so.6 $O/libm.so
[ -f $O/libz.so ] || echo "no libz for arm"; $CC -I$J -I$J/linux -o $O/run verify/arm/run.c -ldl
timeout 110 qemu-aarch64 -L $S -E LD_LIBRARY_PATH=$O $O/run $L "$1"
