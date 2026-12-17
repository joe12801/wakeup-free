#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""树莓派唤醒词包自检：把本目录所有 *_en_raspberry-pi_v2_2_0.ppn 一起加载，并可用 wav 目录逐个检测。

用法：
    python3 test_words.py                 # 只加载（多词同载，不需要 pyaudio）
    python3 test_words.py wav             # 加载 + 用 wav/ 里的 TTS 样本检测（已实测命中的组合）
    python3 test_words.py /some/wavdir    # 指定 wav 目录

需要：已装 pvporcupine 2.2.x，且库已打补丁（apply_patch.sh 或本包 pvporcupine/lib 里对应架构的 .so）。
"""
import glob
import os
import sys
import wave
import array

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ.get("PICOVOICE_ACCESS_KEY", "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==")

# wav 文件名 → ppn 文件名（均为 206 真机实测命中的样本/组合）
WAV_CASES = [
    ("hiada.wav", "hi-ada_en_raspberry-pi_v2_2_0.ppn"),
    ("hiada2.wav", "hi-ada_en_raspberry-pi_v2_2_0.ppn"),
    ("hiamy.wav", "hi-amy_en_raspberry-pi_v2_2_0.ppn"),
    ("hiamy2.wav", "hi-amy_en_raspberry-pi_v2_2_0.ppn"),
    ("hilisa.wav", "hi-lisa_en_raspberry-pi_v2_2_0.ppn"),
    ("hilisa2.wav", "hi-lisa_en_raspberry-pi_v2_2_0.ppn"),
    ("higgoogle2.wav", "hi-google_en_raspberry-pi_v2_2_0.ppn"),
    ("higgoogle_slow.wav", "hi-google_en_raspberry-pi_v2_2_0.ppn"),
    ("heygoogle.wav", "hey-google_en_raspberry-pi_v2_2_0.ppn"),
    ("google_slow.wav", "google_en_raspberry-pi_v2_2_0.ppn"),
    ("himoss.wav", "hi-moss_en_raspberry-pi_v2_2_0.ppn"),
    ("himoss2.wav", "hi-moss_en_raspberry-pi_v2_2_0.ppn"),
    ("hellokitty.wav", "Hello-Kitty_en_raspberry-pi_v2_2_0.ppn"),
    ("hellokitty2.wav", "Hello-Kitty_en_raspberry-pi_v2_2_0.ppn"),
    ("hellokitty_slow.wav", "Hello-Kitty_en_raspberry-pi_v2_2_0.ppn"),
]


def frames(path, fl):
    w = wave.open(path, "rb")
    try:
        assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2, "需要 16k/单声道/16bit wav"
        raw = w.readframes(w.getnframes())
    finally:
        w.close()
    x = array.array("h")
    x.frombytes(raw)
    return [list(x[i:i + fl]) for i in range(0, len(x) - fl + 1, fl)]


def main():
    import pvporcupine

    paths = sorted(glob.glob(os.path.join(HERE, "*_en_raspberry-pi_v2_2_0.ppn")))
    if not paths:
        sys.exit("本目录没有 *_en_raspberry-pi_v2_2_0.ppn")
    print("词表（%d 个）:" % len(paths))
    for p in paths:
        print("  -", os.path.basename(p))
    h = pvporcupine.create(access_key=KEY, keyword_paths=paths)
    print("多词同载 OK: version=%s sample_rate=%d frame_length=%d" % (h.version, h.sample_rate, h.frame_length))
    h.delete()

    if len(sys.argv) > 1:
        wavdir = sys.argv[1]
        if not os.path.isdir(wavdir):
            sys.exit("wav 目录不存在: " + wavdir)
        hit = miss = 0
        for wav, ppn in WAV_CASES:
            wavp = os.path.join(wavdir, wav)
            ppnp = os.path.join(HERE, ppn)
            if not os.path.exists(wavp):
                print("  SKIP 缺 wav:", wav)
                continue
            h = pvporcupine.create(access_key=KEY, keyword_paths=[ppnp])
            hits = [i for i, fr in enumerate(frames(wavp, h.frame_length)) if h.process(fr) >= 0]
            h.delete()
            if hits:
                hit += 1
            else:
                miss += 1
            print("  %s %-18s -> %-40s %s" % ("HIT " if hits else "MISS", wav, ppn, hits[:3]))
        print("检测结果: hit=%d miss=%d" % (hit, miss))
    return 0


if __name__ == "__main__":
    sys.exit(main())
