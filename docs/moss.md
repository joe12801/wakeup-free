# MOSS_all（树莓派英文唤醒词合集 + 2.2.x 补丁库）

对应包：`packages/MOSS_all/`（内含 `README.md`、`variants/README.md` 原包说明）
逐词逐音色实测详见 [`moss-ww-report.md`](moss-ww-report.md) §三。

## 包里有什么

### 顶层 8 个树莓派英文 `.ppn`（`wakeword_multi.py` 会自动一起加载）

| 文件 | 大小 | 说明 |
|---|---:|---|
| `hi-moss_en_raspberry-pi_v2_2_0.ppn` | 2644 | hi-moss（原 MOSS 包的词） |
| `Hello-Kitty_en_raspberry-pi_v2_2_0.ppn` | 4360 | Hello-Kitty（另带 `Hello-Kitty_LICENSE.txt`） |
| `hi-ada_en_raspberry-pi_v2_2_0.ppn` | 2612 | hi-ada |
| `hi-amy_en_raspberry-pi_v2_2_0.ppn` | 2612 | hi-amy |
| `hi-lisa_en_raspberry-pi_v2_2_0.ppn` | 2776 | hi-lisa |
| `hi-google_en_raspberry-pi_v2_2_0.ppn` | 2976 | hi-google ⚠️ 与下面两个互触 |
| `hey-google_en_raspberry-pi_v2_2_0.ppn` | 3008 | hey-google ⚠️ 与 `google` / `hi-google` 互触 |
| `google_en_raspberry-pi_v2_2_0.ppn` | 2612 | google ⚠️ 与上面两个互触 |

全部是 **英文 v2.2.0 树莓派词**，用 pvporcupine **2.2.x**，英文不用 `model_path`。

### 其它文件

| 文件 | 说明 |
|---|---|
| `wakeword.py` | hi-moss 单句唤醒脚本（写死旧 AccessKey，补丁版只要求格式合法） |
| `wakeword_multi.py` | 多词脚本：自动加载同目录所有 `*_en_raspberry-pi_v2_2_0.ppn` |
| `test_words.py` | 自检：8 词同载 + 用 `wav/` 的 15 条 TTS 样本逐对检测（`python3 test_words.py wav` → hit=15 miss=0） |
| `wav/` | 15 条 16k 单声道 TTS 测试样本 |
| `apply_patch.sh` | 一键树莓派补丁脚本（备份 + 按架构替换 6 个 `.so`） |
| `pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so` | **过期 + 激活绕过**（sha256 `9cc21f159cb5…`，与 `porcupine_2.2.x_activation_bypass` 同一文件，206 真机实测） |
| `pvporcupine/lib/raspberry-pi/cortex-a72-aarch64/libpv_porcupine.so` | **过期 + 激活绕过**（sha256 `5aa2f0fe31ef…`，仅静态核对，未上真机） |
| `pvporcupine/lib/raspberry-pi/{arm11,cortex-a53,cortex-a7,cortex-a72}/libpv_porcupine.so` | 只打了过期补丁（32 位 ARM，**激活绕过未做，不可用**） |
| `MOSS.txt` | MOSS 人设（角色扮演提示词）原文 |
| `SHA256SUMS.txt` | 包内全部 56 个文件校验和 |
| `variants/` | 见下表（子目录，不会被 `wakeword_multi.py` 自动加载） |

### `variants/`（同词不同版本 / 旧格式，不自动加载）

| 文件 | 引擎 | 实测 |
|---|---|---|
| `hi-moss_en_raspberry-pi_v2_2_0.B.ppn` | 2.2.1 + 补丁库 | ✅ 4/4（1.31–1.38s） |
| `hi-moss_en_raspberry-pi_v2_2_0.C-bak.ppn` | 2.2.1 + 补丁库 | ✅ 4/4（1.31–1.38s） |
| `hi-moss_en_raspberry-pi_v3_0_0.ppn` | **3.0.5** + [`porcupine_3.0.5_raspberry-pi-aarch64_bypass`](../packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/) | ✅ 4/4（1.31–1.38s，ver 3.0.0）；2.2.1 下报 `3.0.0 vs 2.2.0` |
| `old_v2_1_official_en/` 16 个官方 v2.1.0 词 | **2.1.0** + [`porcupine_2.1.0_raspberry-pi-aarch64_bypass`](../packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/)（本轮新做） | ✅ **16/16 全 4/4**（1.15–1.60s）；2.2.1 下报 `2.1.0 vs 2.2.0` |

16 个旧词：`alexa` `americano` `blueberry` `bumblebee` `computer` `grapefruit` `grasshopper` `hey barista` `hey google` `hey siri` `jarvis` `ok google` `pico clock` `picovoice` `porcupine` `terminator`（文件名含空格，传路径要加引号）。

> 包内 `variants/README.md` 写的「v3.0.0 和 v2.1 都还没有补丁、跑不了」是旧说法；现在 3.0.5 / 2.1.0 补丁库都已就位，见 [`porcupine-3.0.5-bypass.md`](porcupine-3.0.5-bypass.md)、[`porcupine-2.1.0-bypass.md`](porcupine-2.1.0-bypass.md)。

## 树莓派上怎么用

```bash
python3 -m pip install pvporcupine==2.2.1 pyaudio numpy
cd packages/MOSS_all
sh apply_patch.sh            # 自动备份原库，按架构替换 .so
python3 test_words.py        # 8 词同载
python3 test_words.py wav    # 用 wav/ 样本逐个测（hit=15 miss=0）
python3 wakeword.py          # 单句 hi-moss
python3 wakeword_multi.py    # 多词（8 个一起）
```

最小验证：

```python
import pvporcupine
h = pvporcupine.create(
    access_key="s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==",
    keyword_paths=["./hi-moss_en_raspberry-pi_v2_2_0.ppn"],
)
print(h.sample_rate, h.frame_length)   # 16000 512
h.delete()
```

## 补丁点

同 [`porcupine-2.2.x-bypass.md`](porcupine-2.2.x-bypass.md)：aarch64 两个库是「过期检查跳转 + 激活绕过（`mov w20,w0` → `b` / `cbnz` → `mov w20,wzr`）」；32 位 ARM 只有过期检查 `beq→b`（激活未绕过）。

| 架构 | sha256 |
|---|---|
| cortex-a53-aarch64 | `9cc21f159cb59dff6d7ff95c71bc12399ea93e689b28194b6a4d2da0cbf671ac` |
| cortex-a72-aarch64 | `5aa2f0fe31ef75df05c65c301cdac9b8f8e8ff3a52edf6a395748c38d705c4bc` |
| arm11（仅过期） | `0998bf10ff18f091585ae377eb2d06cf960fe0115fbe51edb4dc1242bfa889d9` |
| cortex-a53（32 位，仅过期） | `fc8a9fbeffb304ad6056b2c02d57ad02447395796f5bf1c86487f79154d98b2e` |
| cortex-a7（仅过期） | `0fb0be5ec7310c107e3ba5668d9cdafef8844cf7851088394139ea4402636086` |
| cortex-a72（32 位，仅过期） | `c913c1ea582e6be90d39945f700595a23da5563440d186428bd3bba3c00ffa34` |

## 实测（2026-12-18，192.168.2.206 aarch64 a53，edge-tts 4 音色 + 8 条负样本，灵敏度 0.5）

| 词 | 引擎 | 命中 | 首次命中 | 负样本 |
|---|---|---|---|---|
| hi-moss（顶层 A / B / C） | 2.2.1 | 各 4/4 | 1.31–1.38s | 0/8 |
| Hello-Kitty | 2.2.1 | 4/4 | 1.34–1.44s | 0/8 |
| google | 2.2.1 | 4/4 | 1.12–1.22s | 0/8 |
| hey-google | 2.2.1 | 4/4 | 1.31–1.41s | 0/8 |
| hi-ada | 2.2.1 | 4/4 | 1.25–1.41s | 0/8 |
| hi-amy | 2.2.1 | 4/4 | 1.25–1.34s | 0/8 |
| hi-google | 2.2.1 | 4/4 | 1.31–1.41s | 0/8 |
| hi-lisa | 2.2.1 | 4/4 | 1.31–1.50s | 0/8 |
| hi-moss v3.0.0 | 3.0.5 + 补丁 | 4/4 | 1.31–1.38s | 0/8 |
| old v2.1 16 词 | 2.1.0 + 新补丁 | 16/16 × 4/4 | 1.15–1.60s | 0/32×16 |

- 包内 `test_words.py wav`：8 词同载 OK，`hit=15 miss=0`。
- 交叉互听（8 词两两 × 4 音色）：**只有 google 家族互相触发** —— `google` 检测器被 `hey-google`(4) 与 `hi-google`(4) 触发（共 8 条）；`hey-google ↔ hi-google` 互相 4 条；其余 5 词（hi-moss / Hello-Kitty / hi-ada / hi-amy / hi-lisa）听其它词 0 误触。**建议 google 三词只启用一个。**
- 2.2.1 create 时 stderr 的 `[ERROR] This version of Picovoice software is no longer supported...` / `[ERROR] Forbidden` 可忽略。

## 回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp -r "$PKG/lib/raspberry-pi.bak.<时间>"/* "$PKG/lib/raspberry-pi/"
# 或 pip3 install --force-reinstall --no-deps pvporcupine==2.2.1
```

## 其它

- 4.0.3 新版不认 v2.2.0 的 `.ppn`，所以顶层 8 词只能走 2.2.1；`variants` 里的 v3 / v2.1 词分别走 3.0.5 / 2.1.0（各自独立目录安装，见对应文档）。
- 32 位 ARM（`uname -m` = `armv7l`/`armv6l`）：暂不可用（激活未绕过 + 依赖 `GLIBC_2.28`）。
- 旧 AccessKey 已被官方停用；补丁版对 key 只要求格式合法（32 字节 base64）。
