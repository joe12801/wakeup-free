#!/usr/bin/env python3
"""3.0.5 aarch64 激活绕过补丁冒烟测试。

用法:
  python3 test_smoke.py [file.ppn] [porcupine_params_zh.pv]
不传参数则用内置英文词 porcupine；测树莓派中文 v3 词时传对应 ppn + v3 zh 参数。
"""
import sys
import pvporcupine

KEY = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA=="  # 格式合法即可
if len(sys.argv) > 1:
    kw = dict(keyword_paths=[sys.argv[1]])
    if len(sys.argv) > 2:
        kw["model_path"] = sys.argv[2]
else:
    kw = dict(keywords=["porcupine"])

print("pvporcupine:", pvporcupine.__file__)
h = pvporcupine.create(access_key=KEY, **kw)
print("CREATE_OK sample_rate=%s frame_length=%s version=%s" % (h.sample_rate, h.frame_length, h.version))
print("process(silence)=%s" % (h.process([0] * h.frame_length),))
print("process(silence x20)=%s" % ([h.process([0] * h.frame_length) for _ in range(20)],))
h.delete()
print("DELETE_OK")
