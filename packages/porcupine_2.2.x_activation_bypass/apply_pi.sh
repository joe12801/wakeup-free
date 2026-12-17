#!/bin/sh
# 树莓派 pvporcupine 2.2.1 激活绕过补丁（当前提供 aarch64: a53 / a72）
# 用法: sh apply_pi.sh   （自动识别 CPU，备份原 .so 后替换）
set -e
HERE=$(cd "$(dirname "$0")" && pwd)

PKG=$(python3 -c "import pvporcupine, os; print(os.path.dirname(pvporcupine.__file__))" 2>/dev/null) || {
    echo "[!] 没装 pvporcupine：先 pip3 install pvporcupine==2.2.1"; exit 1; }
VER=$(python3 -c "import importlib.metadata as m; print(m.version('pvporcupine'))" 2>/dev/null || true)
echo "[*] pvporcupine 版本: ${VER:-未知}  ($PKG)"
if [ -n "$VER" ] && [ "$VER" != "2.2.1" ]; then
    echo "[!] 本补丁按 2.2.1 制作，版本不符，未改动"; exit 1
fi

M=$(uname -m)
CPU=$(grep -m1 'CPU part' /proc/cpuinfo 2>/dev/null | awk '{print $NF}' | tr 'A-F' 'a-f')
echo "[*] uname -m=$M  CPU part=$CPU"

case "$M:$CPU" in
  aarch64:0xd03) A=cortex-a53-aarch64 ;;
  aarch64:0xd08) A=cortex-a72-aarch64 ;;
  *) echo "[!] 当前只做了 aarch64 (a53/a72) 的补丁；你的架构 $M/$CPU 还没补，未改动"; exit 2 ;;
esac

T="$PKG/lib/raspberry-pi/$A/libpv_porcupine.so"
[ -f "$T" ] || { echo "[!] 找不到 $T"; exit 1; }
BAK="$T.bak.$(date +%Y%m%d%H%M%S)"
cp "$T" "$BAK"
cp -f "$HERE/raspberry-pi/$A/libpv_porcupine.so" "$T"
echo "[+] 已替换 $A"
echo "    备份: $BAK"
echo "[*] 现在 python3 test_smoke.py <你的.ppn> 应输出 CREATE_OK（stderr 的 ERROR 日志可忽略）"
