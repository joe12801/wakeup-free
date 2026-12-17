#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多唤醒词示例（树莓派）：自动加载同目录下所有 *_raspberry-pi_v2_2_0.ppn
需配合已打补丁的 pvporcupine 2.2.x（apply_patch.sh 打过即可）。

用法：
    python3 wakeword_multi.py
"""
import glob
import os
import struct
import sys

import pvporcupine
import pyaudio

# 用你 wakeword.py 里那个 AccessKey，也可以用环境变量覆盖
ACCESS_KEY = os.environ.get(
    "PICOVOICE_ACCESS_KEY",
    "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==",
)

HERE = os.path.dirname(os.path.abspath(__file__))
PATHS = sorted(glob.glob(os.path.join(HERE, "*_en_raspberry-pi_v2_2_0.ppn")))


def wake_word_of(path):
    """hi-google_en_raspberry-pi_v2_2_0.ppn -> Hi Google"""
    base = os.path.basename(path).split("_en_")[0]
    return base.replace("-", " ").replace("_", " ").title()


def main():
    if not PATHS:
        sys.exit("没有找到 *_en_raspberry-pi_v2_2_0.ppn（把 ppn 文件放到本脚本同目录）")

    print("加载唤醒词:")
    for i, p in enumerate(PATHS):
        print("  [%d] %-14s <- %s" % (i, wake_word_of(p), os.path.basename(p)))

    porcupine = pvporcupine.create(access_key=ACCESS_KEY, keyword_paths=PATHS)
    pa = pyaudio.PyAudio()
    stream = pa.open(
        rate=porcupine.sample_rate,
        channels=1,
        format=pyaudio.paInt16,
        input=True,
        frames_per_buffer=porcupine.frame_length,
    )
    print("开始监听（Ctrl+C 退出）...")
    try:
        while True:
            buf = stream.read(porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * porcupine.frame_length, buf)
            idx = porcupine.process(pcm)
            if idx >= 0:
                print("我听到了！-> %s" % wake_word_of(PATHS[idx]))
    except KeyboardInterrupt:
        pass
    finally:
        stream.stop_stream()
        stream.close()
        pa.terminate()
        porcupine.delete()


if __name__ == "__main__":
    main()
