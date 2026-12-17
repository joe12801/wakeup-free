# Porcupine 2.2.x 激活绕过（实测通过 · 2026-12-18）

> 旧 AccessKey 已被官方停用（服务端 `ACTIVATION_REFUSED`）。本补丁**跳过在线激活**：
> 激活调用返回后直接走成功收尾，不需要有效 AccessKey（但要**格式合法的 32 字节 base64**，如旧 key 或任意 32 字节 base64）。
> 同时保留了上一版「本地过期检查」补丁（ppn expiry）。

## 一、实测结果

| 环境 | 库 | 结果 |
|---|---|---|
| **206 树莓派**（aarch64 / CPU part `0xd03` → cortex-a53-aarch64），pvporcupine 2.2.1 | `hi-moss_en_raspberry-pi_v2_2_0.ppn` + 旧 key | **`CREATE_OK sample_rate=16000 frame_length=512 version=2.2.0`**；`process([0]*512)` = `-1`；`delete()` OK |
| 同上 · 换回原版 .so | 同上 | `PorcupineActivationRefusedError`（对照） |
| Windows 2.2.1（本机） | `xiaoqi_zh_windows_v2_2_0.ppn` + `porcupine_params_zh.pv`(v2.2) | **`CREATE_OK 16000 512 2.2.0`**；`process` `-1`；`delete()` OK |
| Windows 2.2.1 | 内置词 `porcupine`（英文） | `CREATE_OK 16000 512` |

> 注：create 时 stderr 仍会打印一行 `[ERROR] This version of Picovoice software is no longer supported...`（激活失败日志），**属正常，不影响返回成功**。
> 只验证了 create/process(静音)/delete；**真实语音命中未测**（没有音频样本，逻辑上与正常版一致）。

## 二、补丁点

### Windows 2.2.1 `libpv_porcupine.dll`（236,032 字节）

| 偏移 | 原字节 | 改后 | 位置/效果 |
|---|---|---|---|
| `0x99AE` | `85 C0 0F 85 9F 00 00 00` | `E9 86 FB FF FF 90 90 90` | `pv_porcupine_init` 内：`testl %eax,%eax; jne 0x1d634a655` → 无条件跳到成功收尾 `0x1d634a139` |
| `0x8387` | （上一版过期补丁，已含） | — | ppn expiry 检查放行 |

`0x1d634a5a7: call 0x1d6347560`（license 管理器，mode=0 激活）→ `0x1d634a139`：
`movq 0x178(%rbp),%rax; movq 0x68(%rbp),%rdi; movq %rdi,(%rax); xorl %edi,%edi; jmp 0x1d6348b8c` → 返回 0。

- 原版 DLL（2.2.1，无补丁）SHA256 前 16：`6376EFDB1C7A83A4`
- 本包 DLL（过期+激活）SHA256 前 16：`5C073480F58D796E`

### 树莓派 2.2.x aarch64 `.so`

**cortex-a53-aarch64**（146,040 字节）：

| 偏移 | 原指令（LE 字节） | 改后（LE 字节） | 效果 |
|---|---|---|---|
| `0xC060` | `mov w20, w0`（`F4 03 00 2A`） | `b 0xC1EC`（`63 00 00 14`，指令字 `14000063`） | 跳过失败判断，直接去收尾 |
| `0xC064` | `cbnz w0, 0xC264`（`00 10 00 35`） | `mov w20, wzr`（`F4 03 1F 2A`） | 状态清零 |
| `0xADB0` | （上一版过期补丁，已含：`b.eq`→`b 0xAEC4`） | — | expiry 放行 |

上下文：`0xC05C: bl 0x97E0`（license 管理器，`w2=0` 激活）→ 之后直接 `b 0xC1EC`（收尾）→ `0xC214: cbz w20, 0xBD00`（成功路径）。

**cortex-a72-aarch64**（146,040 字节，同为 aarch64 但布局略有不同；仅静态核对，未上真机）：

| 偏移 | 原指令 | 改后 |
|---|---|---|
| `0xBFD0` | `mov w20, w0` | `b 0xC158`（`62 00 00 14`） |
| `0xBFD4` | `cbnz w0, 0xC1D4` | `mov w20, wzr`（`F4 03 1F 2A`） |
| `0xAE0C` | 上一版过期补丁 | — |

- 原版 a53-aarch64 SHA256 前 16：`0C680B65A2446833`
- 本包 a53-aarch64（过期+激活）SHA256 前 16：`9CC21F159CB59DFF`
- 本包 a72-aarch64 SHA256 前 16：`5AA2F0FE31EF75DF`

## 三、安装

### 树莓派（aarch64）

```bash
pip3 install pvporcupine==2.2.1          # 已装 2.2.x 可跳过；2.2.1 已实测
unzip porcupine_2.2.x_activation_bypass.zip -d ~/pv_bypass
cd ~/pv_bypass
sh apply_pi.sh                            # 自动识别 CPU part，备份并替换对应 .so
python3 test_smoke.py /path/hi-moss_en_raspberry-pi_v2_2_0.ppn
```

### Windows

```powershell
pip install pvporcupine==2.2.1
powershell -ExecutionPolicy Bypass -File apply_windows.ps1
python test_smoke.py
```

### 用法示例

```python
import pvporcupine
h = pvporcupine.create(
    access_key="s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==",   # 格式合法即可
    keyword_paths=["./hi-moss_en_raspberry-pi_v2_2_0.ppn"],                    # 英文默认参数
)
print(h.sample_rate, h.frame_length)   # 16000 512
idx = h.process(frame)                 # -1 未命中，>=0 命中
h.delete()
```

中文 v2.2.0 词（Windows）再加 `model_path=".../porcupine_params_zh.pv"`。

## 四、回滚

- 树莓派：`cp "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so.bak.<时间>" <原路径>`，或 `pip3 install --force-reinstall --no-deps pvporcupine==2.2.1`
- Windows：`pip install --force-reinstall --no-deps pvporcupine==2.2.1`，或还原 `.bak_<时间>`

## 五、未覆盖 / 备注

- **arm32 四个库**（arm11 / cortex-a53 / cortex-a7 / cortex-a72）**尚未做激活补丁**（只含原过期补丁）。
  如果你的板子是 32 位系统（`uname -m` = `armv7l`/`armv6l`），告诉我，按同样方法补。
- 206 上现状：pvporcupine 2.2.1 已装；`lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so` 已换成本包补丁版（原版备份在 `/tmp/mosstest/orig_cortex-a53-aarch64.so`，补丁文件在 `/tmp/mosstest/`）。
- 4.0.3 的激活绕过（Windows）见另一个包 `porcupine_4.0.3_windows_bypass.zip`（中文 v4 词可用）；4.0.3 不认 2.2.0 的 .ppn。
- 跨平台不可行：ppn 解密密钥与平台绑定，Windows 的库解不开 Pi 的 ppn（`incorrect format or belongs to a different platform`）。
