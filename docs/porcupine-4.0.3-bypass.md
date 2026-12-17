# pvporcupine 4.0.3 激活绕过（Windows x64 + 树莓派 aarch64）

对应包：

- Windows x64：`packages/porcupine_4.0.3_windows_bypass/`
- 树莓派 / Linux aarch64（cortex-a53-aarch64）：`packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass/`（包内另有说明 `README_4.0.3_树莓派aarch64激活绕过.md`）

> 2026-12-18 实测：
> - **Windows**：`create()` 返回成功，`process()` 20 帧不崩，`delete()` 正常；配 v4 中文词「你好豆包」真实命中；官方 v4 合集 **48 词全部加载成功、42 词全音色命中**（见 [`official-ppn.md`](official-ppn.md)）。
> - **树莓派 aarch64 a53**：官方 v4 树莓派 **20 词全部 4/4 命中**，负样本 0 误触。
>
> 不需要有效 AccessKey（填任意非空字符串即可）。4.0.x 的 `pvporcupine` 在 `import` 时会 `import requests`（在线激活用），绿色环境没有 requests 时需装它或塞一个最小占位模块（本仓库 `test_ppn.py` / `test_smoke.py` 已内置）。

## 一、Windows x64（只改 6 字节）

| 项目 | 值 |
|---|---|
| 文件偏移 | `0xD0C1` |
| 原字节 | `0f 84 3b fa ff ff`（`je 0x1d634d702`） |
| 改后 | `e9 3c fa ff ff 90`（`jmp 0x1d634d702; nop`） |
| 位置 | VA `0x1d634dcc1`，`pv_porcupine_init` 内 |

上下文（license manager 调用 → 状态判断 → 成功分支）：

```
1d634dc7c:  callq 0x1d634ada0        ; license/activation manager → eax = status
1d634dc86:  movl  %eax, %r15d
...
1d634dcbe:  testl %r15d, %r15d
1d634dcc1:  je    0x1d634d702        ; ← 这里：状态==0 才走成功
...
1d634d702:  xorl  %r15d, %r15d       ; 成功路径（清零状态）
```

改成无条件跳转后：license 返回任何状态（包括 `ACTIVATION_REFUSED`）都走成功分支，`r15d` 在成功路径被清零 → `pv_porcupine_init` 返回 0。

- 原版 DLL sha256：`28EBEE32C2FA8E366CFCC389EBAEB7943BFC6741632ECDC03C6854F9BF4022C8`
- 补丁 DLL sha256：`1174D99C33576225B9D099911E9E9E41100B881452B4ABC5EB62947B08B1E00F`

### 安装

```powershell
pip install pvporcupine==4.0.3
cd packages\porcupine_4.0.3_windows_bypass
powershell -ExecutionPolicy Bypass -File apply_403_windows.ps1
python test_smoke.py
```

脚本会：定位 `pvporcupine/lib/windows/amd64/libpv_porcupine.dll` → 备份为 `.bak_<时间>` → 覆盖为补丁版。

### 用法（中文 v4 模型示例）

```python
import pvporcupine
handle = pvporcupine.create(
    access_key="x",                                  # 非空即可，不再校验
    keyword_paths=[r"packages\zh_wakewords\v4_windows\你好豆包_zh_windows_v4_0_0.ppn"],
    model_path=r"packages\zh_wakewords\v4_windows\porcupine_params_zh.pv",
    sensitivities=[0.5],
)
print(handle.sample_rate, handle.frame_length)        # 16000 512
# idx = handle.process(frame)  # -1 未命中，>=0 命中第几个词
handle.delete()
```

内置英文词也可以：`pvporcupine.create(access_key="x", keywords=["porcupine"])` → `CREATE_OK`。

## 二、树莓派 / Linux aarch64（cortex-a53-aarch64，只改 4 字节）

| 项目 | 值 |
|---|---|
| 文件 | `lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so`（201,368 字节） |
| 文件偏移 | `0xF1DC`（本 ELF `.text` 的 `sh_offset == sh_addr`，vaddr 即文件偏移） |
| 原指令 | `f3 03 00 2a` → `mov w19, w0` |
| 改后 | `13 00 80 52` → `mov w19, wzr` |
| 位置 | `pv_porcupine_init`（导出地址 `0xd620`，大小 `0x2460`）内 |

上下文：

```
f1d8: bl  0x8d60          ; license / activation manager（device/access 信息 + "3a359e9" 等字符串）→ w0 = status
f1dc: mov w19, w0         ; ← 改成 mov w19, wzr（强制清零）
...
f214: cbz w19, 0xeeb0     ; status == 0 → 成功路径
f218: ...                 ; 非 0：打 [ERROR] ... 00000136 日志，结尾 mov w24, w19 返回错误
```

- 原版 sha256：`aa72afea704386f7de35129fcca6aef969cc2a61ace7e0e5bb1246d904a45123`
- 补丁 sha256：`689ef6a7ce2503e4ddbdb6e2659ca0d3e2920572068168514088593262250cdd`

> 弯路：`0xd90c bl 0xa0b0`（引用 "best"/"cpu"/"gpu"/"init"）是 XPU / 模型引擎初始化，改它没用，`create()` 仍报 `00000136`。
> 导出的 `pv_porcupine_process@0xb120`、`pv_porcupine_delete@0xafe0` 未改动；函数边界用 `.eh_frame` FDE 恢复。

### 安装

```bash
pip3 install pvporcupine==4.0.3
cd packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass
sh apply_pi403.sh
python3 test_smoke.py ../official_ppn_2026-12-18/raspberry-pi/zh/你好_raspberry-pi.ppn \
        ../official_ppn_2026-12-18/params/porcupine_params_zh.pv
# 期望：CREATE_OK sample_rate=16000 frame_length=512 version=4.0.0
```

脚本校验版本 `4.0.3` + `aarch64` + `CPU part 0xd03`，备份 `.bak.<时间>` 后替换。**只做了 a53**：
`cortex-a72-aarch64`（sha256 `8736d6be…`）与 `cortex-a76-aarch64`（`36bed63a…`）是不同二进制，未做补丁、未测。

### 实测（206，aarch64 a53）

官方 v4 树莓派 20 词（en 16 + zh 4）全部 `4/4` 命中、负样本 0 误触、首次命中 1.14–1.49s（含 300ms 前导静音）。
逐词表见 [`official-ppn.md`](official-ppn.md)。

## 兼容性说明

- 这是 **4.0.3** 的 Windows x64 库。v2.2.0 的 `.ppn`（hi-moss、xiaoqi 等）**仍不认**
  （版本检查 `File is '2.2.0' while library is '4.0.0'`，是另一个本地检查，与激活无关）。
- 中文 v4 Windows 词（`packages/zh_wakewords/v4_windows/`）与 v4 zh 参数直接可用：
  你好豆包 / 再见吧 / 早中晚。
- 平台：Windows x64 与树莓派 aarch64 `cortex-a53-aarch64` 已做并实测；`cortex-a72` / `cortex-a76` aarch64、Linux x86_64、macOS（`.dylib`）尚未做补丁。
- Windows 版配官方 v4 合集（`packages/official_ppn_2026-12-18`）已实测：48 个词全部加载成功，42 个全音色命中，负样本 0 误触（见 [`official-ppn.md`](official-ppn.md)）。

## 回滚

```powershell
$dll = "$(python -c 'import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))')\lib\windows\amd64\libpv_porcupine.dll"
Copy-Item "$dll.bak_*" $dll -Force   # 选最新备份
```
或直接 `pip install --force-reinstall --no-deps pvporcupine==4.0.3`。
