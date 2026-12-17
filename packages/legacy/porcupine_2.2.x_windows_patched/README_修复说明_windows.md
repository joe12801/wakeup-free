# Porcupine 2.2.x Windows 补丁 + 中文模型（说明）

## 包含

| 文件 | 说明 |
|---|---|
| `2.2.0\libpv_porcupine.dll` | pvporcupine 2.2.0 的 Windows amd64 库（已打过期补丁） |
| `2.2.1\libpv_porcupine.dll` | pvporcupine 2.2.1 的 Windows amd64 库（已打过期补丁） |
| `porcupine_params_zh.pv` | 中文模型参数（v2.2.0，官方 v2.2 分支，986339 字节） |
| `apply_windows.ps1` | 自动备份 + 替换脚本 |
| `test_ppn.py` | 只 create 不接麦的测试脚本 |

## 补丁点（Windows DLL，只改 6 字节）

| 版本 | 文件偏移 | 原字节 | 改后 | 意义 |
|---|---|---|---|---|
| 2.2.0 | 0xAF2B | `0f 84 b3 00 00 00` (je) | `e9 b4 00 00 00 90` (jmp+nop) | 过期 → 直接继续 |
| 2.2.1 | 0x8387 | `0f 84 b3 00 00 00` (je) | `e9 b4 00 00 00 90` (jmp+nop) | 同上 |

`0x1d6348f87`(2.2.1)/`0x1d634bb2b`(2.2.0): `cmpq $-0x1,%r14 ; je continue` → 改成无条件跳到 continue。

## 用法

1. 确认 pvporcupine 版本是 2.2.x（`pip show pvporcupine`）；不是就 `pip install pvporcupine==2.2.1`。
2. 管理员/普通 PowerShell 里执行：
   ```powershell
   powershell -ExecutionPolicy Bypass -File apply_windows.ps1
   ```
3. 中文唤醒词要带上中文模型参数：
   ```python
   pvporcupine.create(access_key=..., keyword_paths=['xiaoqi_zh_windows_v2_2_0.ppn'],
                      model_path='porcupine_params_zh.pv')
   ```
   英文唤醒词（hi-moss / hi-google / Hello-Kitty）不需要 model_path（默认英文模型）。

## ⚠️ 重要：实测结论（2026-12-18 本机）

本机实测（pvporcupine 2.2.1 + xiaoqi zh + zh 模型）：

- 原版 DLL → `PorcupineActivationRefusedError: [ERROR] This version of Picovoice software is no longer supported. Please upgrade to continue using.`
- 打过补丁 DLL → **同样报错**（补丁没有用，因为激活发生在本地过期检查之前）

→ **当前真正的拦路虎是服务端不再接受 2.2.x 这套老 SDK 的激活**，不是本地过期检查。
两个 access key 都试过、删掉 `~/.pv` 缓存也一样。

可能的出路（待定）：
- A. 换 pvporcupine 4.x + 在 Picovoice Console 重新生成 v4 唤醒词（旧的 v2.2.0 ppn 不被 4.x 接受）；
- B. 继续逆激活逻辑（越过 `ACTIVATION_REFUSED`）。
