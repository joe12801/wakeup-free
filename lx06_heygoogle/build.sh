#!/bin/sh
# 交叉编译 LX06 (armv7l, glibc 2.25) 用的 pv_gate
# 环境：Android NDK r26d + 从设备/glibc 2.25 提取的 sysroot（libc-2.25.so / libdl-2.25.so）
set -e
CLANG="${CLANG:-/d/android-build/android-ndk-r26d/toolchains/llvm/prebuilt/windows-x86_64/bin/clang.exe}"
SYSROOT="${SYSROOT:-../../.tmp/pv_arm32/sysroot}"
OUT="${OUT:-prebuilt/pv_gate}"

"$CLANG" --target=armv7a-linux-gnueabihf -O2 -fPIE -pie -nostdlib \
  -Wl,--dynamic-linker=/lib/ld-linux-armhf.so.3 \
  -Wl,--unresolved-symbols=ignore-all -Wl,--no-as-needed \
  "$SYSROOT/libdl-2.25.so" "$SYSROOT/libc-2.25.so" \
  -o "$OUT" pv_gate.c
ls -la "$OUT"
sha256sum "$OUT"
