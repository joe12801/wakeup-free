# pvporcupine 3.0.5 Windows 激活绕过

对应包：`packages/porcupine_3.0.5_windows_bypass/`（也内置在 `packages/wakeword_windows/engines/3.0.5/`）

> 2026-12-18 实测：`create()` 返回成功，`process()` 静音不误触，中文 v3 三个词全部真实命中
> （你好北北 4/4、助手 3/4、小华佗 4/4，4 种 TTS 音色，灵敏度 0.5）。
> **不需要有效 AccessKey**（填任意非空字符串即可，旧 key 也可以）。

## 补丁点（只改 6 字节）

| 项目 | 值 |
|---|---|
| 文件偏移 | `0xCB1E`（RVA `0xD71E`，VA `0x1d634d71e`） |
| 原字节 | `0f 84 39 fc ff ff`（`je 0x1d634d35d`） |
| 改后 | `e9 3a fc ff ff 90`（`jmp 0x1d634d35d; nop`） |
| 位置 | `pv_porcupine_init` 内，许可管理器调用之后 |

上下文（与 4.0.3 的 6 字节补丁同一套路）：

```
1d634d6e2: callq 0x1d634ac70        ; license / activation manager → eax = status
1d634d6eb: movl  %eax, %r14d
...
1d634d71b: testl %r14d, %r14d
1d634d71e: je    0x1d634d35d        ; ← 这里：状态==0 才走成功
...
1d634d35d: xorl  %r14d, %r14d       ; 成功路径（清零状态）... jmp 0x1d634ba50 收尾
```

改成无条件跳转后：无论许可管理器返回什么状态（包括 `00000136` 激活拒绝）都进入成功路径。

- 原版 DLL：295,936 字节，sha256 `2499550ef2412231cf2c5ff77e71624fd6299177e71c36f15a41589441c5849f`
- 补丁 DLL：sha256 `e00adb4ed9afef41e1b5bb9fd4e968c3fa3ad388d40c3e70dedab990ecdb081f`
- 对照：替换前用旧 key 调 `create()` 会抛 `PorcupineActivationRefusedError`（`Picovoice Error (code 00000136)`）

## 安装

```powershell
py -m pip install pvporcupine==3.0.5
cd packages\porcupine_3.0.5_windows_bypass
powershell -ExecutionPolicy Bypass -File apply_305_windows.ps1
py test_smoke.py
```

脚本会：校验版本为 3.0.5 且 DLL 大小为 295936 → 备份为 `.bak_<时间>` → 覆盖为补丁版。

## 用法（中文 v3 词）

```python
import pvporcupine
h = pvporcupine.create(
    access_key="x",                                    # 非空即可
    keyword_paths=[r"packages\zh_wakewords\v3_windows\小华佗_zh_windows_v3_0_0.ppn"],
    model_path=r"packages\zh_wakewords\v3_windows\porcupine_params_zh.pv",
    sensitivities=[0.5],
)
print(h.sample_rate, h.frame_length)   # 16000 512
# idx = h.process(frame)  # -1 未命中，>=0 命中
h.delete()
```

v3 Windows 可用的词：小华佗 / 助手 / 你好北北（另外内置 16 个英文词也能用）。
也可直接用 `packages/wakeword_windows/wakeword_win.py` 的 `xiaohuatuo` / `zhushou` / `beibei` 预设。

## 平台/版本提醒

- 3.0.5 只认 `_v3_0_0` 的 `.ppn`，且 `.ppn` 平台必须是 `_windows_`；树莓派/linux 的 v3 词不认。
- 树莓派 aarch64 的 3.0.5 补丁见 `packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/`。

## 回滚

```powershell
$dll = "$(python -c 'import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))')\lib\windows\amd64\libpv_porcupine.dll"
Copy-Item "$dll.bak_*" $dll -Force    # 选要回滚的那个备份
```
或 `py -m pip install --force-reinstall --no-deps pvporcupine==3.0.5`。
