# -*- coding: utf-8 -*-
"""3.0.5 激活绕过补丁冒烟测试。

用法:
    python test_smoke.py [file.ppn] [porcupine_params_zh.pv]
默认用内置英文词 porcupine；测中文 v3 词（你好北北/助手/小华佗）时传 zh 模型参数。
"""
import sys

import pvporcupine

KEY = "x"  # 补丁版任意非空字符串即可


def main():
    if len(sys.argv) >= 2:
        ppn = sys.argv[1]
        kw = dict(keyword_paths=[ppn])
        if len(sys.argv) >= 3:
            kw["model_path"] = sys.argv[2]
    else:
        kw = dict(keywords=["porcupine"])

    h = pvporcupine.create(access_key=KEY, **kw)
    print("CREATE_OK", h.sample_rate, h.frame_length, "version", h.version)
    for _ in range(5):
        assert h.process([0] * h.frame_length) == -1
    print("PROCESS_OK (5 silent frames -> -1)")
    h.delete()
    print("DELETE_OK")


if __name__ == "__main__":
    main()
