#!/usr/bin/env python3
"""用 pvporcupine 测试 .ppn 唤醒词能否被 wav / pcm 音频命中。

用法示例（Windows 绿色引擎，无需 pip 安装 pvporcupine）：
  python tools/test_wav.py \
      --engine packages/wakeword_windows/engines/2.2.1 \
      --ppn    packages/wakeword_windows/ppn/xiaoqi_zh_windows_v2_2_0.ppn \
      --model  packages/wakeword_windows/ppn/porcupine_params_zh_v2_2.pv \
      --wav    packages/wakeword_windows/tts_wakewords/xiaoqi.wav

不传 --engine 时使用当前 Python 环境里已安装的 pvporcupine。
音频要求：16 kHz、单声道、16-bit PCM 的 .wav；或裸 s16le（.raw/.pcm）。
返回码：有命中 0，无命中 2，出错 1。
"""
import argparse
import os
import struct
import sys
import wave

DEFAULT_KEY = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA=="  # 补丁版只校验格式


def load_pcm(path, rate=16000):
    if path.lower().endswith(".wav"):
        with wave.open(path, "rb") as w:
            ch, sw, sr = w.getnchannels(), w.getsampwidth(), w.getframerate()
            data = w.readframes(w.getnframes())
        if ch != 1 or sw != 2 or sr != rate:
            raise SystemExit(
                "[!] %s 是 %dch/%dbit/%dHz，需要 16k 单声道 16bit\n"
                "    可用: ffmpeg -i in.wav -ar 16000 -ac 1 -sample_fmt s16 out.wav" % (path, ch, sw * 8, sr)
            )
        return data
    with open(path, "rb") as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser(description="Test Porcupine wake word .ppn against wav/raw audio")
    ap.add_argument("--engine", help="目录，内含 pvporcupine 包（绿色引擎目录）")
    ap.add_argument("--ppn", action="append", required=True, help=".ppn 文件，可重复传多个")
    ap.add_argument("--model", help="中文等非英文模型参数 porcupine_params_xx.pv")
    ap.add_argument("--wav", action="append", required=True, help="测试音频，可重复")
    ap.add_argument("--access-key", default=DEFAULT_KEY)
    ap.add_argument("--sensitivity", type=float, default=0.5)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    if args.engine:
        sys.path.insert(0, os.path.abspath(args.engine))

    # 4.0.x 的 pvporcupine 在 import 时会 import requests（只有在线激活用到）；
    # 绿色引擎目录里没带 requests，缺它就放一个最小占位模块，避免 import 失败。
    try:
        import requests  # noqa: F401
    except ImportError:
        import types

        m = types.ModuleType("requests")

        class _Ex(Exception):
            pass

        class _HTTPError(_Ex):
            pass

        class _RequestException(_Ex):
            pass

        m.exceptions = types.SimpleNamespace(HTTPError=_HTTPError, RequestException=_RequestException)

        def _post(*a, **k):
            raise _RequestException("requests stub: network activation disabled in this test")

        m.post = _post
        sys.modules["requests"] = m

    try:
        import pvporcupine
    except Exception as e:  # noqa: BLE001
        raise SystemExit("[!] 无法 import pvporcupine: %s\n    先 pip install pvporcupine==2.2.1 / 4.0.3，或传 --engine" % e)

    print("[*] pvporcupine:", pvporcupine.__file__)

    kw = dict(access_key=args.access_key, keyword_paths=[os.path.abspath(p) for p in args.ppn],
              sensitivities=[args.sensitivity] * len(args.ppn))
    if args.model:
        kw["model_path"] = os.path.abspath(args.model)

    try:
        h = pvporcupine.create(**kw)
    except Exception as e:  # noqa: BLE001
        print("[!] create 失败:", type(e).__name__, e)
        if args.verbose:
            raise
        sys.exit(1)

    print("[*] CREATE_OK sample_rate=%s frame_length=%s version=%s" % (h.sample_rate, h.frame_length, h.version))

    hits_total = 0
    fl = h.frame_length
    try:
        for path in args.wav:
            pcm = load_pcm(path, h.sample_rate)
            n = len(pcm) // 2
            samples = struct.unpack("<%dh" % n, pcm[: n * 2])
            hits = []
            for i in range(0, n - fl + 1, fl):
                idx = h.process(list(samples[i:i + fl]))
                if idx >= 0:
                    hits.append((round(i / float(h.sample_rate), 2), idx))
            hits_total += len(hits)
            print("%s  dur=%.2fs  hits=%s" % (os.path.basename(path), n / float(h.sample_rate), hits or "[]"))
    finally:
        h.delete()

    print("[*] DONE hits=%d" % hits_total)
    sys.exit(0 if hits_total else 2)


if __name__ == "__main__":
    main()
