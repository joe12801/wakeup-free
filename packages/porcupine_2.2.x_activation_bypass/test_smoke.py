#!/usr/bin/env python3
"""2.2.x 激活绕过补丁冒烟测试。
用法:
  python3 test_smoke.py <file.ppn> [porcupine_params_xx.pv]
英文词不用第二个参数；中文词传对应 v2.2 的 params 文件。
"""
import sys
import pvporcupine

KEY = "s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA=="  # 格式合法即可(32字节base64)
ppn = sys.argv[1] if len(sys.argv) > 1 else "hi-moss_en_raspberry-pi_v2_2_0.ppn"
model = sys.argv[2] if len(sys.argv) > 2 else None

print("pvporcupine:", pvporcupine.__file__)
kw = dict(access_key=KEY, keyword_paths=[ppn])
if model:
    kw["model_path"] = model
h = pvporcupine.create(**kw)
print("CREATE_OK sample_rate=%s frame_length=%s version=%s" % (h.sample_rate, h.frame_length, h.version))
print("process(silence)=%s" % (h.process([0] * h.frame_length),))
print("process(silence x20)=%s" % ([h.process([0] * h.frame_length) for _ in range(20)],))
h.delete()
print("DELETE_OK")
print("NOTE: create 时 stderr 的 '[ERROR] This version of Picovoice software...' 是激活日志，可忽略")
