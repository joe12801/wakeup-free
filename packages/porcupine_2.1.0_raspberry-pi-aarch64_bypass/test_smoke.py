#!/usr/bin/env python3
"""2.1.0 aarch64 激活绕过补丁冒烟测试。

用法:
  python3 test_smoke.py [file.ppn]
不传参数则用内置英文词 porcupine；测树莓派 v2.1 英文词时传对应 ppn（英文不用 model_path）。
create 时 stderr 的 "[ERROR] Forbidden" 是原激活请求的日志，补丁已忽略返回值，可忽略。
"""
import sys
import pvporcupine

KEY = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA=="  # 格式合法即可
if len(sys.argv) > 1:
    kw = dict(keyword_paths=[sys.argv[1]])
else:
    kw = dict(keywords=["porcupine"])

print("pvporcupine:", pvporcupine.__file__)
h = pvporcupine.create(access_key=KEY, **kw)
print("CREATE_OK sample_rate=%s frame_length=%s version=%s" % (h.sample_rate, h.frame_length, h.version))
print("process(silence)=%s" % (h.process([0] * h.frame_length),))
print("process(silence x20)=%s" % ([h.process([0] * h.frame_length) for _ in range(20)],))
h.delete()
print("DELETE_OK")
