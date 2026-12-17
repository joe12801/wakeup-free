#!/bin/sh
# Porcupine 唤醒词「过期」补丁 —— 应用到本机已安装的 pvporcupine 2.2.x（Raspberry Pi）
# 用法：把本目录（含 pvporcupine/）拷到树莓派上，执行  sh apply_patch.sh
set -e

HERE=$(cd "$(dirname "$0")" && pwd)

PKG=$(python3 -c "import pvporcupine, os; print(os.path.dirname(pvporcupine.__file__))")
echo "[*] pvporcupine 安装目录: $PKG"

if [ ! -d "$PKG/lib/raspberry-pi" ]; then
    echo "[!] 没找到 $PKG/lib/raspberry-pi ，确认装的是 2.2.x 版 (pip show pvporcupine)"
    exit 1
fi

# 备份原始库
BAK="$PKG/lib/raspberry-pi.bak.$(date +%Y%m%d%H%M%S)"
cp -r "$PKG/lib/raspberry-pi" "$BAK"
echo "[*] 原库已备份到: $BAK"

# 覆盖补丁库（按架构目录逐个替换）
for d in "$HERE"/pvporcupine/lib/raspberry-pi/*/; do
    a=$(basename "$d")
    if [ -f "$PKG/lib/raspberry-pi/$a/libpv_porcupine.so" ]; then
        cp -f "$HERE/pvporcupine/lib/raspberry-pi/$a/libpv_porcupine.so" "$PKG/lib/raspberry-pi/$a/libpv_porcupine.so"
        echo "    replaced: $a"
    fi
done

echo "[+] 完成。重新运行 wakeword.py 即可。"
echo "[*] 回滚: cp -r $BAK/* $PKG/lib/raspberry-pi/"
