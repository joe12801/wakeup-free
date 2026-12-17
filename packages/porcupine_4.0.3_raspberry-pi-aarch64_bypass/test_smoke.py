#!/usr/bin/env python3
"""4.0.3 aarch64 激活绕过补丁冒烟测试。

用法:
  python3 test_smoke.py [file.ppn] [porcupine_params_xxx.pv]
不传参数则用内置英文词 porcupine；测官方树莓派 v4 词时传对应 ppn + params/porcupine_params[_语言].pv。
"""
import sys
try:
    import requests  # noqa: F401  (4.0.x 的 pvporcupine import 时需要)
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
