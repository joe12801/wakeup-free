# Porcupine 2.2.x 激活绕过（过期 + 激活）

对应包：`packages/porcupine_2.2.x_activation_bypass/`

> 旧 AccessKey 已被官方停用（服务端 `ACTIVATION_REFUSED`）。本补丁**跳过在线激活**：
> 激活调用返回后直接走成功收尾，不需要有效 AccessKey（但要**格式合法的 32 字节 base64**，用旧 key 或任意 32 字节 base64 均可）。
> 同时保留了上一版「本地过期检查」补丁（`.ppn` expiry）。

## 一、实测结果（2026-12-18）

| 环境 | 库 | 结果 |
|---|---|---|
| 206 树莓派（aarch64 / CPU part `0xd03` → cortex-a53-aarch64），pvporcupine 2.2.1 | `hi-moss_en_raspberry-pi_v2_2_0.ppn` + 旧 key | ✅ `CREATE_OK sample_rate=16000 frame_length=512 version=2.2.0`；5 种 TTS 音色真实命中；负样本不误触 |
| 同上 · 换回原版 `.so` | 同上 | ❌ `PorcupineActivationRefusedError`（对照） |
| Windows 2.2.1 | `xiaoqi_zh_windows_v2_2_0.ppn` + `porcupine_params_zh.pv`(v2.2) | ✅ create / 真实命中（见 `wakeword_windows`） |
| Windows 2.2.1 | 内置词 `porcupine`（英文） | ✅ create 成功 |

> create 时 stderr 仍会打印一行 `[ERROR] This version of Picovoice software is no longer supported...`（激活失败日志），**属正常，不影响返回成功**。

## 二、补丁点

### Windows 2.2.1 `libpv_porcupine.dll`（236,032 字节）

| 偏移 | 原字节 | 改后 | 位置/效果 |
|---|---|---|---|
| `0x99AE` | `85 C0 0F 85 9F 00 00 00` | `E9 86 FB FF FF 90 90 90` | `pv_porcupine_init` 内：`testl %eax,%eax; jne ...` → 无条件跳到成功收尾 |
| `0x8387` | （上一版过期补丁，已含） | — | `.ppn` expiry 检查放行 |

- 原版 DLL sha256 前 16：`6376EFDB1C7A83A4`
- 补丁 DLL sha256 前 16：`5C073480F58D796E`

### 树莓派 2.2.x aarch64 `.so`

**cortex-a53-aarch64**（146,040 字节）：

| 偏移 | 原指令（LE 字节） | 改后（LE 字节） | 效果 |
|---|---|---|---|
| `0xC060` | `mov w20, w0`（`F4 03 00 2A`） | `b 0xC1EC`（`63 00 00 14`） | 跳过失败判断，直接去收尾 |
| `0xC064` | `cbnz w0, 0xC264`（`00 10 00 35`） | `mov w20, wzr`（`F4 03 1F 2A`） | 状态清零 |
| `0xADB0` | （过期补丁：`b.eq` → `b 0xAEC4`） | — | expiry 放行 |

上下文：`0xC05C: bl 0x97E0`（license 管理器，`w2=0` 激活）→ 之后直接 `b 0xC1EC`（收尾）→ `0xC214: cbz w20, 0xBD00`（成功路径）。

**cortex-a72-aarch64**（146,040 字节，布局略有不同；仅静态核对，未上真机）：

| 偏移 | 原指令 | 改后 |
|---|---|---|
| `0xBFD0` | `mov w20, w0` | `b 0xC158`（`62 00 00 14`） |
| `0xBFD4` | `cbnz w0, 0xC1D4` | `mov w20, wzr`（`F4 03 1F 2A`） |
| `0xAE0C` | 上一版过期补丁 | — |

- 原版 a53-aarch64 sha256 前 16：`0C680B65A2446833`
- 本包 a53-aarch64（过期+激活）sha256 前 16：`9CC21F159CB59DFF`
- 本包 a72-aarch64 sha256 前 16：`5AA2F0FE31EF75DF`

### 过期补丁（6 个架构，4 字节）

| 架构 | 地址 | 原 | 改后 |
|---|---|---|---|
| arm11 | 0x9654 | `beq 0x9758` (0x0A00003F) | `b 0x9758` (0xEA00003F) |
| cortex-a53 | 0xA188 | 0x0A000041 | 0xEA000041 |
| cortex-a7 | 0xA258 | 0x0A000041 | 0xEA000041 |
| cortex-a72 | 0xA590 | 0x0A000049 | 0xEA000049 |
| cortex-a53-aarch64 | 0xADB0 | 0x540008A0 | 0x14000045 |
| cortex-a72-aarch64 | 0xAE0C | 0x540006E0 | 0x14000037 |

## 三、安装

### 树莓派（aarch64）

```bash
pip3 install pvporcupine==2.2.1          # 已装 2.2.x 可跳过
cd packages/porcupine_2.2.x_activation_bypass
sh apply_pi.sh                            # 自动识别 CPU part，备份并替换对应 .so
python3 test_smoke.py ../MOSS_all/hi-moss_en_raspberry-pi_v2_2_0.ppn
```

### Windows

```powershell
pip install pvporcupine==2.2.1
cd packages\porcupine_2.2.x_activation_bypass
powershell -ExecutionPolicy Bypass -File apply_windows.ps1
python test_smoke.py
```

（更省事的方式：直接用 `packages/wakeword_windows/`，绿色目录，无需安装 pvporcupine。）

### 用量示例

```python
import pvporcupine
h = pvporcupine.create(
    access_key="s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==",  # 格式合法即可
    keyword_paths=["./hi-moss_en_raspberry-pi_v2_2_0.ppn"],                 # 英文不用 model_path
)
print(h.sample_rate, h.frame_length)   # 16000 512
idx = h.process(frame)                 # -1 未命中，>=0 命中
h.delete()
```

中文 v2.2 词（Windows）需加 `model_path=".../porcupine_params_zh.pv"`。

## 四、回滚

- 树莓派：`cp "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so.bak.<时间>" <原路径>`，或 `pip3 install --force-reinstall --no-deps pvporcupine==2.2.1`
- Windows：`pip install --force-reinstall --no-deps pvporcupine==2.2.1`，或还原 `.bak_<时间>`

## 五、未覆盖 / 备注

- **32 位 ARM 四个库**（arm11 / cortex-a53 / cortex-a7 / cortex-a72）**尚未做激活补丁**（只含原过期补丁），不可用；且旧库依赖 `GLIBC_2.28`，LX06（glibc 2.25）加载会失败。
- 4.0.3 的激活绕过（Windows）见 `packages/porcupine_4.0.3_windows_bypass/`；4.0.3 不认 2.2.0 的 `.ppn`。
- 跨平台不可行：`.ppn` 解密密钥与平台绑定，Windows 库解不开树莓派 `.ppn`。
