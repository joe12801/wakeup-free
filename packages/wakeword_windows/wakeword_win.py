#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Windows 唤醒词（Porcupine 2.2.x / 3.x / 4.x 本地补丁版，激活已绕过）

在哪个目录跑都行（脚本按自身位置找 ppn / 引擎）。

常用：
    python wakeword_win.py                       # 麦克风，默认 xiaoqi（小七，中文 2.2）
    python wakeword_win.py heygoogle             # 麦克风，hey google（英文 2.2）
    python wakeword_win.py hilucy                # 麦克风，hi lucy（英文 2.2）
    python wakeword_win.py doubao                # 麦克风，你好豆包（中文 v4 / 4.0.3）
    python wakeword_win.py xiaohuatuo            # 麦克风，小华佗（中文 v3 / 3.0.5）
    python wakeword_win.py porcupine             # 麦克风，内置 porcupine（英文）
    python wakeword_win.py xiaoqi --wav tts_wakewords/xiaoqi.wav    # 用 wav 验证，不接麦
    python wakeword_win.py --list-devices        # 看麦克风设备
    python wakeword_win.py --list-presets

自定义：--ppn X.ppn [--model params.pv] [--engine 2.2.1|3.0.5|4.0.3]
接麦需要 pyaudio：py -m pip install pyaudio
"""
import argparse
import array
import os
import sys
import time
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
# 旧 AccessKey 已被官方停用；补丁版只要 key 格式合法（32 字节 base64）即可
KEY = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA=="

PRESETS = {
    "xiaoqi":    {"engine": "2.2.1", "ppn": "ppn/xiaoqi_zh_windows_v2_2_0.ppn",   "model": "ppn/porcupine_params_zh_v2_2.pv", "desc": "小七（中文 v2.2）"},
    "heygoogle": {"engine": "2.2.1", "ppn": "ppn/hey-google_en_windows_v2_2_0.ppn", "model": None,                              "desc": "hey google（英文 v2.2）"},
    "hilucy":    {"engine": "2.2.1", "ppn": "ppn/hi-lucy_en_windows_v2_2_0.ppn", "model": None,                              "desc": "hi lucy（英文 v2.2，Orator 默认）"},
    "doubao":    {"engine": "4.0.3", "ppn": "ppn/nihaodoubao_zh_windows_v4_0_0.ppn", "model": "ppn/porcupine_params_zh_v4.pv",  "desc": "你好豆包（中文 v4）"},
    "nihao":     {"engine": "4.0.3", "ppn": "ppn/你好_windows.ppn", "model": "ppn/porcupine_params_zh_v4.pv", "desc": "你好（官方中文 v4）"},
    "kafei":     {"engine": "4.0.3", "ppn": "ppn/咖啡_windows.ppn", "model": "ppn/porcupine_params_zh_v4.pv", "desc": "咖啡（官方中文 v4）"},
    "shuijiao":  {"engine": "4.0.3", "ppn": "ppn/水饺_windows.ppn", "model": "ppn/porcupine_params_zh_v4.pv", "desc": "水饺（官方中文 v4）"},
    "haozhu":    {"engine": "4.0.3", "ppn": "ppn/豪猪_windows.ppn", "model": "ppn/porcupine_params_zh_v4.pv", "desc": "豪猪（官方中文 v4）"},
    "porcupine": {"engine": "2.2.1", "keywords": ["porcupine"],                                                                  "desc": "内置 porcupine（英文）"},
    # 下面这些指向仓库里的 ../zh_wakewords（单独使用本目录时不存在，忽略即可）
    "andrew":    {"engine": "2.2.1", "ppn": "../zh_wakewords/v2_2_0/andrew_zh_windows_v2_2_0.ppn",       "model": "../zh_wakewords/v2_2_0/porcupine_params_zh.pv",                         "desc": "andrew（中文 v2.2）"},
    "beibei":    {"engine": "3.0.5", "ppn": "../zh_wakewords/v3_windows/你好-北北_zh_windows_v3_0_0.ppn",  "model": "../zh_wakewords/v3_windows/porcupine_params_zh.pv",                     "desc": "你好北北（中文 v3）"},
    "zhushou":   {"engine": "3.0.5", "ppn": "../zh_wakewords/v3_windows/助手_zh_windows_v3_0_0.ppn",     "model": "../zh_wakewords/v3_windows/porcupine_params_zh.pv",                     "desc": "助手（中文 v3）"},
    "xiaohuatuo":{"engine": "3.0.5", "ppn": "../zh_wakewords/v3_windows/小华佗_zh_windows_v3_0_0.ppn",   "model": "../zh_wakewords/v3_windows/porcupine_params_zh.pv",                     "desc": "小华佗（中文 v3）"},
    "zaijianba": {"engine": "4.0.3", "ppn": "../zh_wakewords/v4_windows/再见吧_zh_windows_v4_0_0.ppn",   "model": "../zh_wakewords/v4_windows/porcupine_params_zh.pv",                     "desc": "再见吧（中文 v4）"},
    "zaozhongwan":{"engine": "4.0.3", "ppn": "../zh_wakewords/v4_windows/早中晚_zh_windows_v4_0_0.ppn",  "model": "../zh_wakewords/v4_windows/porcupine_params_zh.pv",                     "desc": "早中晚（中文 v4）"},
}


class _QuietStderr(object):
    """把 fd 2 指向 NUL：补丁版激活失败会打一行 [ERROR] ...，属正常，盖掉免得吓人。"""

    def __init__(self, enabled=True):
        self.enabled = enabled
        self.saved = None

    def __enter__(self):
        if self.enabled:
            try:
                self.saved = os.dup(2)
                self.devnull = os.open(os.devnull, os.O_WRONLY)
                os.dup2(self.devnull, 2)
            except Exception:
                self.saved = None
        return self

    def __exit__(self, *exc):
        try:
            if getattr(self, "saved", None) is not None:
                os.dup2(self.saved, 2)
                os.close(self.saved)
                os.close(self.devnull)
        except Exception:
            pass
        return False


def load_engine(name):
    d = os.path.join(HERE, "engines", name)
    if not os.path.isdir(d):
        print("[!] 找不到引擎目录: %s" % d); sys.exit(1)
    # 4.0.x 的 pvporcupine 在 import 时会 import requests（只有在线激活用到，补丁版不会真发请求）；
    # 没装 requests 时塞一个最小占位模块，保持绿色目录不用 pip 装任何东西。
    # 注：2026-12-18 的 wakeword_windows.zip 原版脚本漏了这段，4.0.3 预设会报 ModuleNotFoundError；仓库版已补回。
    try:
        import requests  # noqa: F401
    except ImportError:
        import types
        m = types.ModuleType("requests")

        class _Ex(Exception):
            pass

        m.exceptions = types.SimpleNamespace(
            HTTPError=type("HTTPError", (_Ex,), {}),
            RequestException=type("RequestException", (_Ex,), {}),
        )

        def _post(*a, **k):
            raise m.exceptions.RequestException("requests stub: online activation disabled")

        m.post = _post
        sys.modules["requests"] = m
    sys.path.insert(0, d)
    import pvporcupine
    return pvporcupine


def build(engine, ppn=None, model=None, keywords=None):
    pv = load_engine(engine)
    kw = {"access_key": KEY}
    if ppn:
        kw["keyword_paths"] = [os.path.join(HERE, ppn) if not os.path.isabs(ppn) else ppn]
        if model:
            kw["model_path"] = os.path.join(HERE, model) if not os.path.isabs(model) else model
    else:
        kw["keywords"] = keywords
    return pv.create(**kw)


def wav_frames(path, frame_length, sample_rate):
    w = wave.open(path, "rb")
    try:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    finally:
        w.close()
    if sr != sample_rate:
        print("[!] wav 采样率 %d != %d（需要 16k）: %s" % (sr, sample_rate, path)); sys.exit(1)
    if sw != 2 or ch != 1:
        print("[!] wav 需要 单声道16bit，当前 ch=%d sw=%d: %s" % (ch, sw, path)); sys.exit(1)
    x = array.array("h")
    x.frombytes(raw)
    for i in range(0, len(x) - frame_length + 1, frame_length):
        yield list(x[i:i + frame_length])


def run_wav(h, path):
    n = hits = 0
    for i, frame in enumerate(wav_frames(path, h.frame_length, h.sample_rate)):
        n += 1
        idx = h.process(frame)
        if idx >= 0:
            hits += 1
            print("[HIT] %s  frame=%d  t=%.2fs  keyword_idx=%d" % (os.path.basename(path), i, i * h.frame_length / h.sample_rate, idx))
    print("[*] wav=%s frames=%d hits=%d" % (os.path.basename(path), n, hits))
    return 0 if hits else 2


def run_mic(h, device=None, seconds=0, exit_on_hit=False):
    try:
        import pyaudio
        import struct
    except ImportError:
        print("[!] 接麦需要 pyaudio：py -m pip install pyaudio（或用 --wav 测试）"); sys.exit(1)
    pa = pyaudio.PyAudio()
    try:
        stream = pa.open(
            rate=h.sample_rate, channels=1, format=pyaudio.paInt16, input=True,
            frames_per_buffer=h.frame_length,
            input_device_index=device,
        )
    except Exception as e:
        pa.terminate()
        print("[!] 打不开麦克风: %s\n    用 --list-devices 看设备号，再 --device N" % e); sys.exit(1)
    print("[*] 开始监听（Ctrl+C 退出）...")
    t0 = time.time()
    fl = h.frame_length
    try:
        while True:
            buf = stream.read(fl, exception_on_overflow=False)
            frame = list(struct.unpack_from("<%dh" % fl, buf))
            idx = h.process(frame)
            if idx >= 0:
                print("我听到了！(keyword_idx=%d, t=%.2fs)" % (idx, time.time() - t0), flush=True)
                if exit_on_hit:
                    break
            if seconds and time.time() - t0 >= seconds:
                break
    except KeyboardInterrupt:
        print("\n[*] 退出")
    finally:
        stream.stop_stream()
        stream.close()
        pa.terminate()
    return 0


def list_devices():
    try:
        import pyaudio
    except ImportError:
        print("[!] 没装 pyaudio：pip install pyaudio")
        return 1
    pa = pyaudio.PyAudio()
    try:
        for i in range(pa.get_device_count()):
            info = pa.get_device_info_by_index(i)
            if info.get("maxInputChannels", 0) > 0:
                print("  [%2d] %s" % (i, info.get("name")))
    finally:
        pa.terminate()
    return 0


def main():
    ap = argparse.ArgumentParser(description="Windows 唤醒词（Porcupine 补丁版）", add_help=True)
    ap.add_argument("preset", nargs="?", default="xiaoqi", help="预设: %s" % ", ".join(PRESETS))
    ap.add_argument("--ppn", help="自定义 .ppn 路径（覆盖预设）")
    ap.add_argument("--model", help="自定义 .pv 参数文件（中文词需要）")
    ap.add_argument("--engine", choices=["2.2.1", "3.0.5", "4.0.3"], help="引擎版本（覆盖预设）")
    ap.add_argument("--wav", help="处理 wav 文件而不是麦克风（16k 单声道 16bit）")
    ap.add_argument("--device", type=int, default=None, help="麦克风设备号（--list-devices 查看）")
    ap.add_argument("--seconds", type=float, default=0, help="监听 N 秒后自动退出（0=一直听）")
    ap.add_argument("--exit-on-hit", action="store_true", help="命中一次就退出")
    ap.add_argument("--no-quiet", action="store_true", help="不屏蔽 stderr 的激活失败日志")
    ap.add_argument("--list-devices", action="store_true")
    ap.add_argument("--list-presets", action="store_true")
    args = ap.parse_args()

    if args.list_devices:
        sys.exit(list_devices())
    if args.list_presets:
        for k, v in PRESETS.items():
            print("  %-10s %s  [engine %s]" % (k, v["desc"], v["engine"]))
        sys.exit(0)

    if args.ppn:
        p = {"engine": args.engine or "2.2.1", "ppn": args.ppn, "model": args.model, "desc": "custom"}
    else:
        if args.preset not in PRESETS:
            print("[!] 未知预设 %r；可用: %s" % (args.preset, ", ".join(PRESETS))); sys.exit(1)
        p = dict(PRESETS[args.preset])
        if args.engine:
            p["engine"] = args.engine
        if args.model:
            p["model"] = args.model
    code = 0
    try:
        with _QuietStderr(not args.no_quiet):
            h = build(p["engine"], ppn=p.get("ppn"), model=p.get("model"), keywords=p.get("keywords"))
            try:
                print("[*] preset=%s engine=%s version=%s  sample_rate=%d frame_length=%d" % (
                    args.preset, p["engine"], getattr(h, "version", "?"), h.sample_rate, h.frame_length))
                code = run_wav(h, args.wav) if args.wav else run_mic(
                    h, device=args.device, seconds=args.seconds, exit_on_hit=args.exit_on_hit)
            finally:
                try:
                    h.delete()
                except Exception:
                    pass
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (1 if e.code else 0)
    # 2.2.1 的 DLL 把 [ERROR] 日志写到 C 的 stdout 缓冲里，进程退出时才 flush。
    # 先把我们自己的输出冲干净，再把 fd 1 永久指向 NUL，退出时的日志就冲不出来了。
    try:
        sys.stdout.flush()
    except Exception:
        pass
    if not args.no_quiet:
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
        except Exception:
            pass
    sys.exit(code)


if __name__ == "__main__":
    main()
