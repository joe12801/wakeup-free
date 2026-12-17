#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""官方 ppn 合集自检：逐个用 4.0.3 引擎加载，可选再跑 TTS wav 检测。

用法：
    python test_ppn.py                     # 只加载（不接麦、不需要 pvaudio）
    python test_ppn.py --wav               # 加载 + 用 tts_wakewords 里的 wav 检测
    python test_ppn.py --engine D:\\x\\engines\\4.0.3   # 指定引擎目录（默认找 ../wakeword_windows/engines/4.0.3）

说明：本合集里所有 ppn 都是官方 v4.0.0 文件，要用 4.0.3 引擎；2.2.1 引擎加载会报错（正常）。
"""
import argparse
import array
import os
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA=="
PARAMS = {
    "en": "porcupine_params.pv", "zh": "porcupine_params_zh.pv", "de": "porcupine_params_de.pv",
    "es": "porcupine_params_es.pv", "fr": "porcupine_params_fr.pv", "it": "porcupine_params_it.pv",
    "ja": "porcupine_params_ja.pv", "ko": "porcupine_params_ko.pv", "pt": "porcupine_params_pt.pv",
}
# wav → (ppn 相对路径, 语言)；全部为本机 TTS 合成、已实测命中的样本
WAV_CASES = [
    ("kafei.wav", "windows/zh/咖啡_windows.ppn", "zh"),
    ("kafei2.wav", "windows/zh/咖啡_windows.ppn", "zh"),
    ("shuijiao.wav", "windows/zh/水饺_windows.ppn", "zh"),
    ("shuijiao2.wav", "windows/zh/水饺_windows.ppn", "zh"),
    ("haozhu.wav", "windows/zh/豪猪_windows.ppn", "zh"),
    ("nihao_slow.wav", "windows/zh/你好_windows.ppn", "zh"),
    ("nihao_twice.wav", "windows/zh/你好_windows.ppn", "zh"),
    ("alexa2.wav", "windows/en/alexa_windows.ppn", "en"),
    ("jarvis.wav", "windows/en/jarvis_windows.ppn", "en"),
    ("computer.wav", "windows/en/computer_windows.ppn", "en"),
    ("terminator.wav", "windows/en/terminator_windows.ppn", "en"),
    ("bumblebee.wav", "windows/en/bumblebee_windows.ppn", "en"),
    ("heysiri.wav", "windows/en/hey siri_windows.ppn", "en"),
    ("okgoogle2.wav", "windows/en/ok google_windows.ppn", "en"),
    ("heygoogle4.wav", "windows/en/hey google_windows.ppn", "en"),
]


def frames(path, fl):
    w = wave.open(path, "rb")
    try:
        assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2
        raw = w.readframes(w.getnframes())
    finally:
        w.close()
    x = array.array("h")
    x.frombytes(raw)
    return [list(x[i:i + fl]) for i in range(0, len(x) - fl + 1, fl)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", default=os.path.join(HERE, "..", "wakeword_windows", "engines", "4.0.3"))
    ap.add_argument("--wav", action="store_true", help="顺带跑 TTS wav 检测")
    args = ap.parse_args()
    eng = os.path.abspath(args.engine)
    if not os.path.isdir(eng):
        sys.exit("[!] 找不到引擎目录: %s（--engine 指定）" % eng)
    sys.path.insert(0, eng)
    # 4.0.x 的 pvporcupine 在 import 时会 import requests（只用于在线激活，补丁版不会真发请求）；
    # 绿色引擎目录不用 pip 装任何依赖，这里在缺少 requests 时塞一个最小占位模块。
    try:
        import requests  # noqa: F401
    except ImportError:
        import types
        _m = types.ModuleType("requests")

        class _Ex(Exception):
            pass

        _m.exceptions = types.SimpleNamespace(
            HTTPError=type("HTTPError", (_Ex,), {}),
            RequestException=type("RequestException", (_Ex,), {}),
        )
        _m.post = lambda *a, **k: (_ for _ in ()).throw(_m.exceptions.RequestException("requests stub"))
        sys.modules["requests"] = _m
    import pvporcupine

    files = []
    for lang in sorted(os.listdir(os.path.join(HERE, "windows"))):
        d = os.path.join(HERE, "windows", lang)
        for f in sorted(os.listdir(d)):
            if f.endswith(".ppn"):
                files.append((lang, os.path.join(d, f)))
    ok = bad = 0
    for lang, f in files:
        try:
            h = pvporcupine.create(access_key=KEY, keyword_paths=[f], model_path=os.path.join(HERE, "params", PARAMS[lang]))
            h.delete()
            ok += 1
        except Exception as e:
            bad += 1
            print("  ERR %-30s %s" % (os.path.basename(f), str(e)[:100]))
    print("加载测试: ok=%d fail=%d（共 %d 个 windows ppn）" % (ok, bad, len(files)))

    if args.wav:
        hit = miss = 0
        for wavname, rel, lang in WAV_CASES:
            wav = os.path.join(HERE, "tts_wakewords", wavname)
            h = pvporcupine.create(access_key=KEY, keyword_paths=[os.path.join(HERE, rel)],
                                   model_path=os.path.join(HERE, "params", PARAMS[lang]))
            hits = [i for i, fr in enumerate(frames(wav, h.frame_length)) if h.process(fr) >= 0]
            h.delete()
            if hits:
                hit += 1
            else:
                miss += 1
            print("  %s %-16s -> %-26s %s" % ("HIT " if hits else "MISS", wavname, os.path.basename(rel), hits[:2]))
        print("TTS 检测: hit=%d miss=%d（miss 允许：TTS 发音/语速差异）" % (hit, miss))
    return 0 if bad == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
