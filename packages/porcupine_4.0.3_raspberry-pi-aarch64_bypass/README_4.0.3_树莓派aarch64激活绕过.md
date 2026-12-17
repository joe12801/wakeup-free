# pvporcupine 4.0.3 树莓派 / aarch64 激活绕过（cortex-a53-aarch64）

对应包：`packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass/`

> 2026-12-18 实测（`192.168.2.206`，aarch64，CPU part `0xd03` → cortex-a53-aarch64，pvporcupine 4.0.3）：
> 替换前 `create()` 抛 `PorcupineActivationRefusedError`（`00000136`）；
> 替换后官方 v4 树莓派 20 个词（en 16 + zh 4）**全部创建成功，4/4 音色命中，负样本 0 误触**。
> 详见 [`docs/official-ppn.md`](../../docs/official-ppn.md)。

## 补丁点（只改 4 字节）

| 项目 | 值 |
|---|---|
| 文件 | `lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so`（201,368 字节） |
| 文件偏移 | `0xF1DC`（本 ELF 的 `.text` 段 `sh_offset == sh_addr`，vaddr 即文件偏移） |
| 原指令 | `f3 03 00 2a` → `mov w19, w0` |
| 改后 | `13 00 80 52` → `mov w19, wzr`（等价 `mov w19, #0`） |
| 位置 | `pv_porcupine_init`（`0xd620`，大小 `0x2460`）内，许可/激活函数返回之后 |

上下文：

```
f1d8: bl  0x8d60          ; license / activation manager（x0=struct, 其它参数含 device/access、字符串 "3a359e9" 等）→ w0 = status
f1dc: mov w19, w0         ; ← 改成 mov w19, wzr（强制清零）
...
f214: cbz w19, 0xeeb0     ; status == 0 走成功路径
f218: ...                 ; 非 0：打日志 [ERROR] ... 00000136，最后 mov w24, w19 返回错误
```

状态强行清零后 `cbz w19` 必然进成功分支，等价于 Windows 版把 `je` 改成 `jmp`、3.0.5 aarch64 版把 `mov w21, w0` 改成 `mov w21, #0`。

- 原版 sha256：`aa72afea704386f7de35129fcca6aef969cc2a61ace7e0e5bb1246d904a45123`
- 补丁 sha256：`689ef6a7ce2503e4ddbdb6e2659ca0d3e2920572068168514088593262250cdd`

### 走过的弯路（别踩）

- `0xd90c bl 0xa0b0`（引用 "best"/"cpu"/"gpu"/"init" 等字符串）是 **XPU / 模型引擎初始化**，不是许可判定；
  改 `0xd910 mov w24, w0` / `0xd914 cbnz w0, #0xdc78` 没有任何效果，`create()` 仍报 `00000136`。
- 真正决定成败的是 `0xf1d8` 的许可函数及其返回值 `w0`：`0xf1dc` 之后还有一大段清理逻辑，
  所以要在 `0xf1dc` 把状态寄存器清零，而不是去改后面较早出现的分支。

## 安装

```bash
pip3 install pvporcupine==4.0.3
cd packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass
sh apply_pi403.sh
python3 test_smoke.py \
    ../official_ppn_2026-12-18/raspberry-pi/zh/你好_raspberry-pi.ppn \
    ../official_ppn_2026-12-18/params/porcupine_params_zh.pv
# 期望：CREATE_OK sample_rate=16000 frame_length=512 version=4.0.0
```

`apply_pi403.sh` 会校验 pvporcupine 版本为 4.0.3、识别 `CPU part 0xd03`（仅 aarch64），
把对应 `.so` 备份为 `.bak.<时间>` 后替换；CPU 不符时**不会改动任何文件**。

英文词不用传 `model_path`：

```bash
python3 test_smoke.py ../official_ppn_2026-12-18/raspberry-pi/en/jarvis_raspberry-pi.ppn
```

## 实测结果（206 真机，灵敏度 0.5）

| 目录 | 词数 | 加载 | 4/4 全音色命中 | 负样本误触 | 首次命中 |
|---|---|---|---|---|---|
| `raspberry-pi/en/`（16 词） | 16 | 16/16 | 16 | 0 | 1.20–1.49s |
| `raspberry-pi/zh/`（你好/咖啡/水饺/豪猪） | 4 | 4/4 | 4 | 0 | 1.14–1.43s |
| **合计** | **20** | **20/20** | **20** | **0** | 含 300ms 前导静音 |

逐词表见 [`docs/official-ppn.md`](../../docs/official-ppn.md)；负样本为每语言 1 条普通句子（与 Windows 测试同一批音频）。

## 局限

- 目前只做了 **cortex-a53-aarch64**（树莓派 3B/3B+/Zero 2 W、206 测试机）。`cortex-a72-aarch64`
  （sha256 `8736d6be…`）与 `cortex-a76-aarch64`（sha256 `36bed63a…`）是**不同的二进制**，未做补丁、未测。
- 32 位 ARM（LX06 等 armv7l）4.0.3 没有对应库，不在支持范围。
- 仅用 TTS 合成语音验证，未测真人/远场/噪声场景。

## 回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so.bak."* "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so"
```
或直接 `pip3 install --force-reinstall --no-deps pvporcupine==4.0.3`。
