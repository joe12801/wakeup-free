# pvporcupine 2.1.0 树莓派 / aarch64 激活绕过（cortex-a53-aarch64）

对应包：`packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/`

> 2026-12-18 实测（206，aarch64，CPU part `0xd03` → cortex-a53-aarch64，pvporcupine 2.1.0）：
> 原版 `.so` 下 `create()` 抛 `PorcupineInvalidArgumentError`（连打两行 `[ERROR] Forbidden`，是 2.1.0 对旧 key 的在线激活被服务端拒绝的结果）；
> 替换本补丁后 `CREATE_OK sample_rate=16000 frame_length=512 version=2.1.0`，
> **`MOSS_all/variants/old_v2_1_official_en/` 里 16 个官方英文 v2.1 树莓派词全部 4/4 命中、负样本 0 误触**。
>
> 为什么需要它：2.1.0 格式的 `.ppn`（文件名不带版本后缀的 `*_raspberry-pi.ppn`）在 2.2.1 / 3.0.5 / 4.0.3 下都报
> `keyword file belongs to a different version of the library. keyword file is '2.1.0' while the library is '2.2.0'`，
> 只能用 pvporcupine **2.1.x** 引擎加载。

## 补丁点（只改 4 字节）

| 项目 | 值 |
|---|---|
| 文件 | `lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so`（249,848 字节） |
| 文件偏移 | `0x4CFC`（本 ELF 的 `.text` `sh_offset == sh_addr == 0x4000`，vaddr 即文件偏移） |
| 原指令 | `f3 03 00 2a` → `mov w19, w0` |
| 改后 | `f3 03 1f 2a` → `mov w19, wzr` |
| 位置 | `pv_porcupine_init`（导出地址 `0x4740`，大小 1512 字节）内，许可/激活检查 `bl 0xe5d0` 之后 |

上下文：

```
4cd8: ldr  x1, [sp, #0xa0]
4cdc: mov  x0, x28
4ce0: str  xzr, [sp, #0x118]
4ce4: bl   0xe400              ; 初始化激活上下文 → w0 = 0
4ce8: mov  w19, w0
4cec: cbnz w0, 0x4d0c          ; 失败 → 清理并返回错误码
4cf0: ldr  x0, [sp, #0x118]
4cf4: mov  x1, x21             ; access_key
4cf8: bl   0xe5d0              ; license / activation 检查（联网）→ 旧 key 返回 3
4cfc: mov  w19, w0             ; ← 改成 mov w19, wzr（强制清零）
4d00: ldr  x0, [sp, #0x118]
4d04: bl   0xe800              ; 释放临时上下文
4d08: cbz  w19, 0x4b1c         ; status==0 → 成功路径
4d0c: ...                      ; 非 0：清理并返回 w19（Python 侧抛 PorcupineInvalidArgumentError）
```

- 只改 `0x4CFC` 这一处即可；`0x4CE8` 的 `mov w19, w0` 是 `0xe400` 的返回值（实测为 0），不需要动。
- 原版 sha256：`bd56af3b1086c5d2728f1ed39d190de25fa73dc29197a97e9571ed08b94abc6e`
- 补丁 sha256：`7724adccd11b2b08ad3f47c50ff9f1179321310dcee3eda696111fb567d4ad5d`
- 导出的 `pv_porcupine_process@0x4d30`、`pv_porcupine_delete@0x40d0` 未改动。

## 安装

```bash
python3 -m pip install pvporcupine==2.1.0     # 与 2.2.1/3.0.5/4.0.3 冲突，请装在独立 venv 或 --target 目录
cd packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass
sh apply_pi210.sh                             # 校验版本 2.1.0 + CPU part 0xd03 + 原版 sha，备份后替换
python3 test_smoke.py ../MOSS_all/variants/old_v2_1_official_en/alexa_raspberry-pi.ppn
# 期望：CREATE_OK sample_rate=16000 frame_length=512 version=2.1.0
```

用独立目录安装时（不污染系统里的 2.2.1）：

```bash
pip3 install --no-deps --target /tmp/pv210 pvporcupine==2.1.0
cp packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so \
   /tmp/pv210/pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so
PYTHONPATH=/tmp/pv210 python3 packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/test_smoke.py \
   packages/MOSS_all/variants/old_v2_1_official_en/alexa_raspberry-pi.ppn
```

## 实测（206，aarch64 a53，灵敏度 0.5，4 个英文音色）

`MOSS_all/variants/old_v2_1_official_en/` 的 16 个词全部 `4/4` 命中、负样本（中英文各 4 条）0 误触：

| 词 | 音色命中 | 词 | 音色命中 |
|---|---|---|---|
| alexa | 4/4 | hey barista | 4/4 |
| americano | 4/4 | hey google | 4/4 |
| blueberry | 4/4 | hey siri | 4/4 |
| bumblebee | 4/4 | jarvis | 4/4 |
| computer | 4/4 | ok google | 4/4 |
| grapefruit | 4/4 | pico clock | 4/4 |
| grasshopper | 4/4 | picovoice | 4/4 |
| terminator | 4/4 | porcupine | 4/4 |

首次命中 1.15–1.60s（含 300ms 前导静音）。逐词明细与测试方法见 [`docs/moss-ww-report.md`](../../docs/moss-ww-report.md)。

对照（未打补丁、2.2.1 引擎加载 v2.1 词）：
`[ERROR] keyword file belongs to a different version of the library. keyword file is '2.1.0' while the library is '2.2.0'`（16/16 加载失败）。

## 局限

- 只做了 **cortex-a53-aarch64**（206 / 树莓派 3B+ 等 CPU part `0xd03`）；`cortex-a72` / `cortex-a76` aarch64 是不同二进制，未做、未测。
- 只做了 pvporcupine **2.1.0**；2.1.1–2.1.4 未测（库不同，补丁偏移不能用）。
- Windows 的 2.1.0 DLL 未做补丁；这批旧词只有 raspberry-pi 平台版本，Windows 用不上（Windows 请用同名的 v2.2 词，见 `packages/wakeword_windows/ppn/`）。
- 2.1.x 的 `KeywordPaths` 官方词文件名带空格（`hey google_raspberry-pi.ppn`），脚本传路径时注意加引号。

## 回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so.bak."* \
   "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so"
# 或 pip3 install --force-reinstall --no-deps pvporcupine==2.1.0
```
