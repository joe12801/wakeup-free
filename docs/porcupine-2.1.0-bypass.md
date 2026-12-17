# pvporcupine 2.1.0 激活绕过（树莓派 / aarch64 cortex-a53）

对应包：`packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/`（包内说明：`README_2.1.0_树莓派aarch64激活绕过.md`）

> 2026-12-18 实测（206，aarch64，CPU part `0xd03` → cortex-a53-aarch64，pvporcupine 2.1.0）：
> 原版 `.so` 下 `create()` 抛 `PorcupineInvalidArgumentError`（同时 stderr 打 `[ERROR] Forbidden`，是 2.1.0 在线激活被服务端拒绝）；
> 打补丁后 `CREATE_OK sample_rate=16000 frame_length=512 version=2.1.0`，
> `MOSS_all/variants/old_v2_1_official_en/` 的 **16 个官方英文 v2.1 树莓派词全部 4/4 命中**、负样本 0 误触。

## 为什么需要 2.1.0 引擎

`old_v2_1_official_en/` 里的 `.ppn` 是 **v2.1.0** 格式（文件名不带版本后缀的 `*_raspberry-pi.ppn`）。
2.2.1 / 3.0.5 / 4.0.3 都会拒绝加载：

```
[ERROR] keyword file belongs to a different version of the library. keyword file is `2.1.0` while the library is `2.2.0`.
```

所以只能装 `pvporcupine==2.1.0`（PyPI 有 `py3-none-any` wheel，内含 Windows / macOS / Linux / 树莓派各架构库）。2.1.0 的 Python API 与 2.2.x 一样：`create(access_key=..., keyword_paths=[...])`。

## 补丁点（只改 4 字节）

| 项目 | 值 |
|---|---|
| 文件 | `lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so`（249,848 字节） |
| 文件偏移 | `0x4CFC`（本 ELF `.text` 的 `sh_offset == sh_addr == 0x4000`，vaddr 即文件偏移） |
| 原指令 | `f3 03 00 2a` → `mov w19, w0` |
| 改后 | `f3 03 1f 2a` → `mov w19, wzr` |
| 位置 | `pv_porcupine_init`（导出地址 `0x4740`，大小 1512 字节）内，`bl 0xe5d0` 之后 |

上下文：

```
4cd8: ldr  x1, [sp, #0xa0]
4cdc: mov  x0, x28
4ce0: str  xzr, [sp, #0x118]
4ce4: bl   0xe400              ; 初始化激活上下文 → w0 = 0
4ce8: mov  w19, w0
4cec: cbnz w0, 0x4d0c          ; 失败 → 报错返回
4cf0: ldr  x0, [sp, #0x118]
4cf4: mov  x1, x21             ; access_key
4cf8: bl   0xe5d0              ; license / activation 检查（联网）→ 旧 key 返回 3
4cfc: mov  w19, w0             ; ← 改成 mov w19, wzr
4d00: ldr  x0, [sp, #0x118]
4d04: bl   0xe800              ; 释放上下文
4d08: cbz  w19, 0x4b1c         ; status==0 → 成功路径
4d0c: ...                      ; 非 0：清理并返回 w19（Python 侧 PorcupineInvalidArgumentError）
```

- 只改 `0x4CFC` 一处即可（改 `0x4CE8` 无效：`0xe400` 返回 0，真正拒绝的是 `0xe5d0` 的返回值）。
- 原版 sha256：`bd56af3b1086c5d2728f1ed39d190de25fa73dc29197a97e9571ed08b94abc6e`
- 补丁 sha256：`7724adccd11b2b08ad3f47c50ff9f1179321310dcee3eda696111fb567d4ad5d`
- 导出符号：`pv_porcupine_init@0x4740`、`pv_porcupine_process@0x4d30`、`pv_porcupine_delete@0x40d0`、`pv_porcupine_version@0x4e10`。

## 安装

```bash
# 建议装到独立目录，避免覆盖系统里的 2.2.1
pip3 install --no-deps --target /tmp/pv210 pvporcupine==2.1.0
cp packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so \
   /tmp/pv210/pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/
PYTHONPATH=/tmp/pv210 python3 packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/test_smoke.py \
   packages/MOSS_all/variants/old_v2_1_official_en/alexa_raspberry-pi.ppn
# 期望：CREATE_OK sample_rate=16000 frame_length=512 version=2.1.0
```

如果就是要在系统环境装 2.1.0（会替换掉系统的 2.2.1）：

```bash
pip3 install pvporcupine==2.1.0
cd packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass && sh apply_pi210.sh
```

`apply_pi210.sh` 会校验版本 == 2.1.0、`aarch64` + `CPU part 0xd03`、原版 sha256，备份 `.bak.<时间>` 后替换；已是补丁版则跳过。

## 实测

| 项目 | 结果 |
|---|---|
| 加载 | 16/16 个 v2.1 词 `create()` 成功（version 2.1.0） |
| 命中 | 16/16 词 × 4 英文音色 = **64/64**，首次命中 1.15–1.60s（含 300ms 前导静音） |
| 负样本 | 中英文各 4 条 × 16 词 = 0 误触 |
| 包内脚本 | `apply_pi210.sh` 替换/备份/幂等/版本守卫 四条路径均实测通过 |

逐词表见 [`moss-ww-report.md`](moss-ww-report.md) §3.3。

## 局限

- 只做 **cortex-a53-aarch64**；a72 / a76 aarch64 未做。
- 只做 **2.1.0**；2.1.1–2.1.4 未测。
- Windows 2.1.0 未做（这批旧词只有 raspberry-pi 平台版；Windows 用 v2.2 同名词即可）。
- 文件名含空格的词（`hey google_raspberry-pi.ppn` 等）传路径要加引号。

## 回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so.bak."* \
   "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so"
# 或 pip3 install --force-reinstall --no-deps pvporcupine==2.1.0
```
