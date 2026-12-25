#!/bin/sh
# Builds lib/arm64-v8a/libvalley.so for the phone with plain clang and lld: the few C declarations it needs are in native/ndk/, and the phone's own
# libraries are stood in for by empty ones with the same names (the linker only wants to know which library holds which name).
set -e; cd "$(dirname "$0")/.."; O=build/arm; J=/usr/lib/jvm/java-21-openjdk-amd64/include; mkdir -p $O/inc $O/stub $O/lib/arm64-v8a; ln -sfn /usr/include/vulkan $O/inc/vulkan; ln -sfn /usr/include/vk_video $O/inc/vk_video
T="--target=aarch64-linux-android28 -march=armv8-a -mno-outline-atomics"; F="-std=gnu11 -O2 -fno-math-errno -ffp-contract=fast -fPIC -fvisibility=hidden -ffunction-sections -fno-stack-protector -nostdlibinc -Inative/ndk -I$O/inc -I$J -I$J/linux -Wall -Wno-missing-field-initializers"
for f in app valley vk; do clang $T $F -c native/$f.c -o $O/$f.o & done; wait; for f in app valley vk; do [ -f $O/$f.o ]; done
stub(){ n=$1; shift; { for s in "$@"; do echo ".globl $s"; echo ".type $s,%function"; echo "$s: ret"; done; } > $O/stub/$n.s; clang $T -c $O/stub/$n.s -o $O/stub/$n.o; ld.lld -m aarch64linux -shared -soname lib$n.so $O/stub/$n.o -o $O/stub/lib$n.so; }
stub c memcpy memmove memset memcmp bcmp strlen strncpy strcmp strncmp strchr malloc calloc realloc free qsort atoi abs clock_gettime pthread_create pthread_join pthread_mutex_lock pthread_mutex_unlock pthread_cond_wait pthread_cond_timedwait pthread_cond_broadcast fopen fread fwrite fclose remove abort
stub m sinf cosf tanf sincosf sqrtf powf floorf ceilf roundf expf exp2f logf hypotf atan2f fmodf ldexpf fminf fmaxf sqrt sin cos pow exp round floor
stub z inflateInit_ inflate inflateEnd; stub log __android_log_print; stub android ANativeWindow_fromSurface ANativeWindow_release
stub vulkan $(llvm-nm -u $O/*.o | awk '{print $2}' | grep '^vk[A-Z]' | grep -v "^vk\(Open\|Close\|Buf\|Tex\|Upload\|Mips\|To\|Read\|Ring\|Begin\|Submit\|SubmitWait\|Pipe\|Pass\|End\|Use\|Programs\|Layers\|PassKeep\|BufFree\|BufUpload\|TexFree\|BuildPipe\)$" | sort -u)
ld.lld -m aarch64linux -shared -soname libvalley.so --no-undefined --gc-sections --hash-style=both -z max-page-size=16384 -z now -z relro --build-id=none -s $O/app.o $O/valley.o $O/vk.o -L$O/stub -lc -lm -lz -llog -landroid -lvulkan -o $O/lib/arm64-v8a/libvalley.so
llvm-readelf -d $O/lib/arm64-v8a/libvalley.so | grep -i "needed\|soname\|textrel"; llvm-readelf --dyn-syms $O/lib/arm64-v8a/libvalley.so | grep -c Java_; ls -la $O/lib/arm64-v8a/libvalley.so
