# -*- coding: utf-8 -*-
"""测试 .ppn 能否被 pvporcupine 加载（不接麦克风，只 create）。
用法: python test_ppn.py <ppn路径> <access_key> [model_path]
"""
import sys
import pvporcupine

ppn = sys.argv[1]
key = sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else None
try:
    kw = dict(access_key=key, keyword_paths=[ppn])
    if model:
        kw["model_path"] = model
    p = pvporcupine.create(**kw)
    print("CREATE_OK sample_rate=%d frame_length=%d" % (p.sample_rate, p.frame_length))
    p.delete()
except Exception as e:
    print("CREATE_ERR %s: %s" % (type(e).__name__, str(e)[:600]))
