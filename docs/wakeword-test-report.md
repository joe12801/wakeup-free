# 全部唤醒词实测报告（2026-12-18）

> 范围：`packages/` 下**每一个** `.ppn` 唤醒词 + 三个引擎内置的 16 个英文词。
> 官方 v4 多语言合集（`packages/official_ppn_2026-12-18/`，48 个 Windows 词 + 20 个树莓派词）的实测另见 [`official-ppn.md`](official-ppn.md)。
> 结论：**除「派蒙派蒙（linux x86_64 平台）」因缺少 Linux x86_64 机器未跑外，其余 15 个 `.ppn` 文件 + 3 个引擎内置的 16 个英文词全部可用**；
> 其中 3 个词在默认灵敏度 0.5 下只命中部分音色（andrew 3/4、助手 3/4、蛋卷 2/4、可莉可莉 1/4），
> 把灵敏度提到 0.7 后可莉可莉 4/4，其余不变（见下）。

## 一、测试环境与方法

| 项目 | 内容 |
|---|---|
| 测试机 A（Windows） | Windows 本机，Python 3.13，绿色引擎 `packages/wakeword_windows/engines/`（2.2.1 / 3.0.5 / 4.0.3） |
| 测试机 B | `192.168.2.206`（Armbian，aarch64，CPU part `0xd03` → cortex-a53-aarch64，Python 3.10）<br>pvporcupine 3.0.5 + 本仓库补丁 `.so`（v3 树莓派词）；pvporcupine 2.2.1 + 补丁 `.so`（hi-moss） |
| 音频 | edge-tts 合成，每个词 **4 种音色**：中文 `zh-CN-Xiaoxiao / Xiaoyi / Yunxi / Yunyang`；英文 `en-US-Aria / Jenny / Guy / Christopher`。16 kHz 单声道 16-bit wav，前后各加 0.3s / 0.5s 静音；每词 1 条语音 |
| 判定 | 按 `handle.process()` 帧轮询（frame=512，32ms/帧），任意帧返回 `>=0` 记为命中；灵敏度默认 **0.5**，0.5 下 0 命中时补测 0.7（及 0.3 对照） |
| 负样本 | 每个词同一引擎吃 1 条无关长句（中文「今天天气不错，我们出去走走吧。」；英文 "Hello there, how are you doing today? The weather is nice."） |
| 交叉误触 | 8 个 Windows 中文词两两互测：每个 ppn 听另外 12 个中文词 × 4 音色（48 条），看会不会被别词唤醒 |

> 说明：音频是 TTS 合成，不是真人；真人/麦克风距离/噪声下的灵敏度与误唤醒率未测。

## 二、Windows（本机）结果

### 2.1 手头 `.ppn` 文件

| 唤醒词 | 文件 | 需要的 SDK / 引擎 | 命中音色（sensitivity=0.5） | 结论 |
|---|---|---|---|---|
| 小七 | `wakeword_windows/ppn/xiaoqi_zh_windows_v2_2_0.ppn` | 2.2.1（ver 2.2.0）+ v2.2 zh 参数 | **4/4**（1.15s~1.44s） | ✅ |
| andrew | `zh_wakewords/v2_2_0/andrew_zh_windows_v2_2_0.ppn` | 2.2.1 + v2.2 zh 参数 | **3/4**（Xiaoyi 未命中） | ✅ |
| hey google | `wakeword_windows/ppn/hey-google_en_windows_v2_2_0.ppn` | 2.2.1（英文，无需 model） | **4/4**（1.31s~1.41s） | ✅ |
| 你好北北 | `zh_wakewords/v3_windows/你好-北北_zh_windows_v3_0_0.ppn` | **3.0.5**（新补丁）+ v3 zh 参数 | **4/4**（1.41s~1.57s） | ✅ |
| 助手 | `zh_wakewords/v3_windows/助手_zh_windows_v3_0_0.ppn` | 3.0.5 + v3 zh 参数 | **3/4**（Xiaoyi 未命中） | ✅ |
| 小华佗 | `zh_wakewords/v3_windows/小华佗_zh_windows_v3_0_0.ppn` | 3.0.5 + v3 zh 参数 | **4/4**（1.31s~1.41s） | ✅ |
| 你好豆包 | `wakeword_windows/ppn/nihaodoubao_zh_windows_v4_0_0.ppn` | 4.0.3（ver 4.0.0）+ v4 zh 参数 | **4/4**（1.44s~1.66s） | ✅ |
| 再见吧 | `zh_wakewords/v4_windows/再见吧_zh_windows_v4_0_0.ppn` | 4.0.3 + v4 zh 参数 | **4/4**（1.31s~1.44s） | ✅ |
| 早中晚 | `zh_wakewords/v4_windows/早中晚_zh_windows_v4_0_0.ppn` | 4.0.3 + v4 zh 参数 | **4/4**（1.38s~1.54s） | ✅ |

### 2.2 引擎自带 16 个英文内置词

`alexa` `americano` `blueberry` `bumblebee` `computer` `grapefruit` `grasshopper` `hey barista`
`hey google` `hey siri` `jarvis` `ok google` `pico clock` `picovoice` `porcupine` `terminator`

- 在 **2.2.1、3.0.5（补丁版）、4.0.3** 三个引擎下逐词测试：**全部 16/16 词 × 4 音色 = 4/4 命中**，负样本 0 命中。
- 附注：`porcupine`、`hey google` 等内置词与单独 `.ppn` 文件效果一致（同一份模型数据）。

### 2.3 负样本与交叉误触

- 所有 9 个 `.ppn` + 48 个内置词组合：无关长句 **全部 0 命中**。
- 8 个中文 `.ppn` 交叉互听（每个 48 条别词音频）：**全部 0 误触**（包括「你好北北 ↔ 你好豆包」「派蒙 ↔ 派蒙派蒙」这类同前缀词）。

## 三、aarch64（206）结果

| 唤醒词 | 文件 | 库 | 命中音色（0.5） | 备注 | 结论 |
|---|---|---|---|---|---|
| Hi Moss | `MOSS_all/hi-moss_en_raspberry-pi_v2_2_0.ppn` | 2.2.1 + a53-aarch64 补丁 | **4/4**（1.31s~1.38s） | 负样本 0 命中 | ✅ |
| 可莉可莉 | `zh_wakewords/v3_raspberry-pi/可莉可莉_zh_raspberry-pi_v3_0_0.ppn` | 3.0.5 + a53-aarch64 补丁 | **1/4**（仅 Xiaoxiao） | **0.7 灵敏度 → 4/4**（1.38s~1.6s）；0.3 → 0/4 | ✅（建议 0.7） |
| 派蒙 | `zh_wakewords/v3_raspberry-pi/派蒙_zh_raspberry-pi_v3_0_0.ppn` | 3.0.5 + a53-aarch64 补丁 | **4/4**（1.22s~1.31s） | — | ✅ |
| 蛋卷 | `zh_wakewords/v3_raspberry-pi/蛋卷_zh_raspberry-pi_v3_0_0.ppn` | 3.0.5 + a53-aarch64 补丁 | **2/4**（Yunxi / Yunyang） | 0.3 / 0.7 均为 2/4（Xiaoxiao/Xiaoyi 不命中） | ✅（男声更稳） |
| 魔镜 | `zh_wakewords/v3_raspberry-pi/魔镜_zh_raspberry-pi_v3_0_0.ppn` | 3.0.5 + a53-aarch64 补丁 | **4/4**（1.18s~1.31s） | — | ✅ |
| 派蒙派蒙 | `zh_wakewords/v3_raspberry-pi/派蒙派蒙_zh_linux_v3_0_0.ppn` | 3.0.5（linux x86_64） | — | 206 上报 `incorrect format or belongs to a different platform`：该 `.ppn` 是 **linux x86_64** 平台，树莓派库解不开；本机没有 Linux x86_64 环境（WSL 被禁），**未测** | ⚠️ 未验证 |

对照：两个 3.0.5 补丁库在打补丁前，`create()` 均抛 `PorcupineActivationRefusedError`（`00000136`）；补丁后全部 `CREATE_OK version=3.0.0 sample_rate=16000 frame_length=512`。

## 四、未覆盖 / 限制

1. **未测**：`派蒙派蒙_zh_linux_v3_0_0.ppn`（需要 Linux x86_64；`packages/zh_wakewords/v3_raspberry-pi/` 目录里的这个文件对树莓派无效）。
2. **32 位 ARM（LX06 / 小爱音箱 Pro）仍不可用**：仓库里的 2.2.x 32 位库只有过期补丁、没有激活绕过，且依赖 `GLIBC_2.28`（LX06 只有 2.25）。本次新增的 3.0.5 补丁只做了 Windows x64 与 aarch64（cortex-a53）。
3. **只测了 TTS 合成语音**（每词 4 音色），真人、远场、底噪下的命中率与误唤醒率需要真机麦克风再验证。
4. 灵敏度 0.5 是 Porcupine 的「平衡」默认值；`可莉可莉` 建议 0.7，`蛋卷` 可试 0.6~0.7。
5. 所有测试均为本地离线：补丁版不联网、不需要有效 AccessKey（任意非空字符串 / 旧 key 均可）。

## 五、复现

```bash
# Windows：逐词跑（示例：小华佗 v3，需 3.0.5 引擎）
cd packages/wakeword_windows
python wakeword_win.py xiaohuatuo --wav D:\audio\xiaohuatuo.wav
# 或通用脚本（4 音色 × 全部词）
python ..\..\tools\test_wav.py --engine engines\3.0.5 ^
    --ppn ..\zh_wakewords\v3_windows\小华佗_zh_windows_v3_0_0.ppn ^
    --model ..\zh_wakewords\v3_windows\porcupine_params_zh.pv ^
    --wav D:\audio\xiaohuatuo.wav

# 206 aarch64：v3 树莓派词（先 sh packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/apply_pi305.sh）
python3 packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/test_smoke.py \
    packages/zh_wakewords/v3_raspberry-pi/派蒙_zh_raspberry-pi_v3_0_0.ppn \
    packages/zh_wakewords/v3_windows/porcupine_params_zh.pv
```
