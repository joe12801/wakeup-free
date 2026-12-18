#!/bin/sh
# Linux x86_64 pvporcupine 2.2.1 / 3.0.5 / 4.0.3 激活绕过补丁
# 用法: sh apply_linux.sh
# 自动识别已安装的 pvporcupine 版本，备份原 .so 后替换 lib/linux/x86_64/libpv_porcupine.so
set -e
HERE=$(cd "$(dirname "$0")" && pwd)

if [ "$(uname -s)" != "Linux" ] || [ "$(uname -m)" != "x86_64" ]; then
    echo "[!] 本补丁只适用于 Linux x86_64（当前 $(uname -s)/$(uname -m)），未改动"; exit 2
fi

PKG=$(python3 -c "import pvporcupine, os; print(os.path.dirname(pvporcupine.__file__))" 2>/dev/null) || {
    echo "[!] 没装 pvporcupine：先 pip3 install pvporcupine==<2.2.1|3.0.5|4.0.3>"; exit 1; }
VER=$(python3 -c "import importlib.metadata as m; print(m.version('pvporcupine'))" 2>/dev/null || true)
echo "[*] pvporcupine 版本: ${VER:-未知}  ($PKG)"

case "$VER" in
  2.2.1|3.0.5|4.0.3) ;;
  *) echo "[!] 只做了 2.2.1 / 3.0.5 / 4.0.3 的 Linux x86_64 补丁，当前 ${VER:-未知} 未改动"; exit 1 ;;
esac

SRC="$HERE/x86_64/$VER/libpv_porcupine.so"
T="$PKG/lib/linux/x86_64/libpv_porcupine.so"
[ -f "$SRC" ] || { echo "[!] 找不到 $SRC"; exit 1; }
[ -f "$T" ] || { echo "[!] 找不到 $T"; exit 1; }

BAK="$T.bak.$(date +%Y%m%d%H%M%S)"
cp "$T" "$BAK"
cp -f "$SRC" "$T"
echo "[+] 已替换 $VER -> lib/linux/x86_64/libpv_porcupine.so"
echo "    备份: $BAK"
echo "[*] 现在 python3 test_smoke.py 应输出 CREATE_OK version=..."
