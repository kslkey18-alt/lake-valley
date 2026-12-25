#!/bin/sh
cd "$(dirname "$0")/.."; clang -std=gnu11 -O2 -g -Wall -Wno-missing-field-initializers native/test.c native/valley.c native/vk.c -o build/vktest -lvulkan -lz -lm -lpthread
