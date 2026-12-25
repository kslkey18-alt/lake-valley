#!/bin/sh
# app_run.sh msg.bin [hw] : the app's C side driven from Java, with the Vulkan checks on
cd "$(dirname "$0")/.."; J=/usr/lib/jvm/java-21-openjdk-amd64; mkdir -p build/jv
clang -std=gnu11 -O1 -g -Wall -Wno-missing-field-initializers -DCHECK=2 -fPIC -shared -I$J/include -I$J/include/linux native/app.c native/valley.c native/vk.c -o build/libvalley.so -lvulkan -lz -lm -lpthread || exit 1
$J/bin/javac -d build/jv verify/AppRun.java app/src/app/lakevalley/walk/Native.java && VK_ICD_FILENAMES=$(ls /usr/share/vulkan/icd.d/lvp*.json | head -1) timeout 110 $J/bin/java -Xcheck:jni -cp build/jv app.lakevalley.walk.AppRun "$@"
