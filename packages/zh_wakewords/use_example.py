"""中文唤醒词最小用法示例（配 pvporcupine 4.0.3 / v4_windows 文件）。

用法:
    set PICOVOICE_ACCESS_KEY=你的AccessKey
    python use_example.py
"""
import os
import sys

import pvporcupine

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- 换成你要的 .ppn 及其同版本 model ----
PPN = os.path.join(HERE, "v4_windows", "你好豆包_zh_windows_v4_0_0.ppn")
MODEL = os.path.join(HERE, "v4_windows", "porcupine_params_zh.pv")
# 换 v3 文件时: PPN 用 v3_windows/*.ppn, MODEL 用 v3_windows/porcupine_params_zh.pv, 并 pip install pvporcupine==3.0.5
ACCESS_KEY = os.environ.get("PICOVOICE_ACCESS_KEY", "")


def main():
    if not ACCESS_KEY:
        print("请先设置环境变量 PICOVOICE_ACCESS_KEY")
        return 1
    handle = pvporcupine.create(
        access_key=ACCESS_KEY,
        keyword_paths=[PPN],
        model_path=MODEL,
        sensitivities=[0.5],
    )
    print("CREATE_OK sample_rate=%d frame_length=%d" % (handle.sample_rate, handle.frame_length))
    try:
        # 真机用法（需要 sounddevice + 麦克风）:
        #   import sounddevice as sd
        #   def cb(indata, frames, t, status):
        #       kw = handle.process(indata[:, 0].astype("int16"))
        #       if kw >= 0: print("命中", kw)
        #   with sd.InputStream(device=None, channels=1, samplerate=handle.sample_rate,
        #                       blocksize=handle.frame_length, dtype="int16", callback=cb):
        #       input("按回车退出...")
        pass
    finally:
        handle.delete()
    return 0


if __name__ == "__main__":
    sys.exit(main())
