#!/bin/sh
# 树莓派 / aarch64 pvporcupine 2.1.0 激活绕过补丁（当前提供 cortex-a53-aarch64）
# 用法: sh apply_pi210.sh   （自动识别 CPU，备份原 .so 后替换）
set -e
HERE=$(cd "$(dirname "$0")" && pwd)

PKG=$(python3 -c "import pvporcupine, os; print(os.path.dirname(pvporcupine.__file__))" 2>/dev/null) || {
    echo "[!] 没装 pvporcupine：先 pip3 install pvporcupine==2.1.0"; exit 1; }
VER=$(python3 -c "import importlib.metadata as m; print(m.version('pvporcupine'))" 2>/dev/null || true)
echo "[*] pvporcupine 版本: ${VER:-未知}  ($PKG)"
if [ -n "$VER" ] && [ "$VER" != "2.1.0" ]; then
    echo "[!] 本补丁按 2.1.0 制作，版本不符，未改动"; exit 1
fi

M=$(uname -m)
CPU=$(grep -m1 'CPU part' /proc/cpuinfo 2>/dev/null | awk '{print $NF}' | tr 'A-F' 'a-f')
echo "[*] uname -m=$M  CPU part=$CPU"

case "$M:$CPU" in
  aarch64:0xd03) A=cortex-a53-aarch64 ;;
  *) echo "[!] 目前只做了 aarch64 cortex-a53（CPU part 0xd03）的 2.1.0 补丁；当前 $M/$CPU 未改动"; exit 2 ;;
esac

T="$PKG/lib/raspberry-pi/$A/libpv_porcupine.so"
[ -f "$T" ] || { echo "[!] 找不到 $T"; exit 1; }
CUR=$(sha256sum "$T" | awk '{print $1}')
WANT_ORIG=bd56af3b1086c5d2728f1ed39d190de25fa73dc29197a97e9571ed08b94abc6e
WANT_PATCH=7724adccd11b2b08ad3f47c50ff9f1179321310dcee3eda696111fb567d4ad5d
if [ "$CUR" = "$WANT_PATCH" ]; then
    echo "[*] 已经是补丁版（sha256 $CUR），无需替换"; exit 0
fi
if [ "$CUR" != "$WANT_ORIG" ]; then
    echo "[!] 当前 .so sha256 与 2.1.0 原版不一致（$CUR），为避免改错文件，未改动"; exit 1
fi
BAK="$T.bak.$(date +%Y%m%d%H%M%S)"
cp "$T" "$BAK"
cp -f "$HERE/raspberry-pi/$A/libpv_porcupine.so" "$T"
echo "[+] 已替换 $A"
echo "    备份: $BAK"
echo "[*] 现在 python3 test_smoke.py <v2.1树莓派.ppn> 应输出 CREATE_OK（stderr 的 [ERROR] Forbidden 可忽略）"
