# MOSS_all + wakeword_windows 新包实测（2026-12-18）

> 一页汇报版：[`moss-ww-report.html`](moss-ww-report.html)（已发布到 https://joe12801.github.io/wakeword-report/moss-ww-report.html ）

> 范围：`MOSS_all.zip`（树莓派 8 词 + 3 个 variants + 16 个旧 v2.1 官方词）与 `wakeword_windows.zip`（Windows 8 个 `.ppn` + 2.2.1 / 4.0.3 各自 16 个内置英文词）逐词逐音色实测。
> 结论：
>
> - **信号处理全部正常**：`wakeword_windows` 8 个 `.ppn` + 两套引擎各 16 个内置词（40 个用例）**全部 4/4 命中**；
>   `MOSS_all` 顶层 8 词 + hi-moss 另外两个 build = 10/10 个词 4/4；hi-moss v3.0.0 用 3.0.5 补丁库 **4/4**；
>   `variants/old_v2_1_official_en/` 16 个旧 v2.1 官方词用**本轮新做的 pvporcupine 2.1.0 补丁** **16/16 全 4/4**；全部负样本 0 误触。
> - **发现一个包内脚本 bug**：`wakeword_windows.zip` 里的 `wakeword_win.py` 漏了 4.0.x 的 `requests` 占位模块，
>   在没装 `requests` 的机器上 5 个 4.0.3 预设（`doubao/nihao/kafei/shuijiao/haozhu`）会直接 `ModuleNotFoundError` 崩溃（2.2.1 预设不受影响）。
>   底层引擎和 `.ppn` 没问题；仓库版 `wakeword_win.py` 已补回占位模块，15 个预设逐个实测命中。
> - **使用注意**：`google` / `hey google` / `hi google` 三个词会互相触发（词里都含 google），**不要同时启用**；
>   其余 5 个词（hi-moss / Hello-Kitty / hi-ada / hi-amy / hi-lisa）互听 0 误触。

## 一、测试环境与方法

| 项目 | 内容 |
|---|---|
| 测试机 A（Windows） | Windows 本机，Python 3.13，直接使用 `wakeword_windows.zip` 自带的 `engines/2.2.1`、`engines/4.0.3`（补丁版，无系统 pvporcupine、无 `requests`） |
| 测试机 B | `192.168.2.206`（Armbian，aarch64，CPU part `0xd03` → cortex-a53-aarch64，Python 3.10）：系统 pvporcupine 2.2.1（2.2.1 补丁库）；`/tmp/pv305` pvporcupine 3.0.5（3.0.5 补丁库）；`/tmp/pv210` pvporcupine 2.1.0（**新做**的 2.1.0 补丁库） |
| 音频 | edge-tts 合成，每个词 4 个音色：英文 `en-US-Aria / Jenny / Guy / Christopher`，中文 `zh-CN-Xiaoxiao / Xiaoyi / Yunxi / Yunyang`；16 kHz 单声道 16-bit wav，前 300ms 静音 + 后 700ms 静音 |
| 判定 | 按 `process()` 512 样本 / 帧（32ms）逐帧喂，任意帧 `>=0` 记命中；灵敏度 **0.5**，全部一次通过故未调灵敏度 |
| 负样本 | 每个词都喂 **8 条**无关长句（英文 4 音色 “Hello there, how are you doing today? The weather is really nice.” + 中文 4 音色「今天天气不错，我们出去走走吧。」），共 0 误触 |
| 交叉互听 | 同语言词之间互相喂：Windows 中文 6 词互听（`xiaoqi/doubao/nihao/kafei/shuijiao/haozhu`）、`heygoogle ↔ hilucy`；206 上 MOSS 8 词互听（每词听其余 7 词 × 4 音色 = 28 条音频） |

> 音频仍为 TTS 合成音，不是真人；真人 / 远场 / 噪声 / 误唤醒率未测。

## 二、wakeword_windows.zip（Windows 本机）

### 2.1 `ppn/` 目录 8 个 `.ppn`

| 预设 | `.ppn` | 引擎（version） | 命中音色 | 首次命中时间 | 负样本 | 结论 |
|---|---|---|---|---|---|---|
| 小七 xiaoqi | `xiaoqi_zh_windows_v2_2_0.ppn` + zh_v2_2 | 2.2.1 (2.2.0) | **4/4** | 1.15–1.44s | 0/8 | ✅ |
| hey google | `hey-google_en_windows_v2_2_0.ppn` | 2.2.1 (2.2.0) | **4/4** | 1.31–1.41s | 0/8 | ✅ |
| hi lucy（新增） | `hi-lucy_en_windows_v2_2_0.ppn` | 2.2.1 (2.2.0) | **4/4** | 1.31–1.47s | 0/8 | ✅ |
| 你好豆包 doubao | `nihaodoubao_zh_windows_v4_0_0.ppn` + zh_v4 | 4.0.3 (4.0.0) | **4/4** | 1.44–1.66s | 0/8 | ✅ |
| 你好（官方） | `你好_windows.ppn` + zh_v4 | 4.0.3 (4.0.0) | **4/4** | 1.15–1.31s | 0/8 | ✅ |
| 咖啡（官方） | `咖啡_windows.ppn` + zh_v4 | 4.0.3 (4.0.0) | **4/4** | 1.06–1.25s | 0/8 | ✅ |
| 水饺（官方） | `水饺_windows.ppn` + zh_v4 | 4.0.3 (4.0.0) | **4/4** | 1.31–1.44s | 0/8 | ✅ |
| 豪猪（官方） | `豪猪_windows.ppn` + zh_v4 | 4.0.3 (4.0.0) | **4/4** | 1.09–1.31s | 0/8 | ✅ |

官方 4 个中文词与 `official_ppn_2026-12-18/windows/zh/` 是同一份文件（sha256 相同），本轮用本包引擎与参数重测仍全中。

### 2.2 两套引擎内置的 16 个英文词

- 2.2.1 引擎 `keywords=[...]` 16 词：**全部 4/4**（首次命中 1.15–1.60s）。
- 4.0.3 引擎 `keywords=[...]` 16 词：**全部 4/4**（首次命中 1.15–1.60s，与 2.2.1 基本一致）。

`alexa`、`americano`、`blueberry`、`bumblebee`、`computer`、`grapefruit`、`grasshopper`、`hey barista`、`hey google`、`hey siri`、`jarvis`、`ok google`、`pico clock`、`picovoice`、`porcupine`、`terminator`。

### 2.3 ⚠️ 发现的问题：zip 原版 `wakeword_win.py` 的 4.0.3 预设会崩

用 `wakeword_windows.zip` 原样解压后的脚本运行（本机 Python 没装 `requests`）：

```
python wakeword_win.py doubao --wav ...   → ModuleNotFoundError: No module named 'requests'
  File "...\engines\4.0.3\pvporcupine\_util.py", line 15, in <module>
    import requests
```

原因：4.0.3 版 `pvporcupine` 在 `import` 时就会 `import requests`（只给在线激活用），
上一版仓库脚本在 `load_engine()` 里塞了一个 `requests` 占位模块，**新 zip 的脚本把这段弄丢了**。
`xiaoqi / heygoogle / hilucy / porcupine`（2.2.1 引擎）不受影响；底层 4.0.3 引擎与 5 个 v4 词本身没问题
（注入占位模块后 4/4 全中，见 2.1 表）。

**仓库版已修复**：在 `load_engine()` 重新加入 `requests` 占位模块，并保留原来的 v3 预设（`beibei / zhushou / xiaohuatuo / zaijianba / zaozhongwan / andrew`）与 `--engine 3.0.5`。
修复后用脚本自带 `--wav` 模式逐个验了全部 15 个预设：

| 预设 | 引擎 | 结果 | 预设 | 引擎 | 结果 |
|---|---|---|---|---|---|
| xiaoqi | 2.2.1 | HIT | xiaohuatuo | 3.0.5 | HIT |
| heygoogle | 2.2.1 | HIT | beibei | 3.0.5 | HIT |
| hilucy | 2.2.1 | HIT | zhushou | 3.0.5 | HIT |
| andrew | 2.2.1 | HIT（「安德鲁」） | zaijianba | 4.0.3 | HIT |
| porcupine | 2.2.1 | HIT | zaozhongwan | 4.0.3 | HIT |
| doubao | 4.0.3 | HIT | nihao | 4.0.3 | HIT |
| kafei | 4.0.3 | HIT | shuijiao | 4.0.3 | HIT |
| haozhu | 4.0.3 | HIT | | | |

反例（xiaoqi←porcupine、hilucy←Hello-Kitty、doubao←英文长句、haozhu←中文长句）均 `hits=0`、返回码 2。

> 如果你要把 `wakeword_windows.zip` 直接发给别人用：要么让对方 `pip install requests`，要么从仓库 `packages/wakeword_windows/wakeword_win.py` 取修复版。

### 2.4 中文 6 词交叉互听

`xiaoqi / doubao / nihao / kafei / shuijiao / haozhu` 每个 ppn 听其余 5 词 × 4 音色：**全部 0 误触**（含「你好 ↔ 你好豆包」「咖啡 ↔ 水饺」这类近音/同前缀词）。

## 三、MOSS_all.zip（206，aarch64 a53）

### 3.1 顶层 8 个词 + `variants/` 三个 hi-moss build（pvporcupine 2.2.1，ver 2.2.0）

| 词 | 文件 | 命中音色 | 首次命中时间 | 负样本 | 结论 |
|---|---|---|---|---|---|
| hi-moss | `hi-moss_en_raspberry-pi_v2_2_0.ppn` | **4/4** | 1.31–1.38s | 0/8 | ✅ |
| hi-moss（B build） | `variants/hi-moss_en_raspberry-pi_v2_2_0.B.ppn` | **4/4** | 1.31–1.38s | 0/8 | ✅ |
| hi-moss（C build） | `variants/hi-moss_en_raspberry-pi_v2_2_0.C-bak.ppn` | **4/4** | 1.31–1.38s | 0/8 | ✅ |
| Hello-Kitty | `Hello-Kitty_en_raspberry-pi_v2_2_0.ppn` | **4/4** | 1.34–1.44s | 0/8 | ✅ |
| google | `google_en_raspberry-pi_v2_2_0.ppn` | **4/4** | 1.12–1.22s | 0/8 | ✅（注意互触，见 §4） |
| hey-google | `hey-google_en_raspberry-pi_v2_2_0.ppn` | **4/4** | 1.31–1.41s | 0/8 | ✅（注意互触） |
| hi-ada | `hi-ada_en_raspberry-pi_v2_2_0.ppn` | **4/4** | 1.25–1.41s | 0/8 | ✅ |
| hi-amy | `hi-amy_en_raspberry-pi_v2_2_0.ppn` | **4/4** | 1.25–1.34s | 0/8 | ✅ |
| hi-google | `hi-google_en_raspberry-pi_v2_2_0.ppn` | **4/4** | 1.31–1.41s | 0/8 | ✅（注意互触） |
| hi-lisa | `hi-lisa_en_raspberry-pi_v2_2_0.ppn` | **4/4** | 1.31–1.50s | 0/8 | ✅ |

包内自带的 `test_words.py wav`（8 词同载 + 15 条随包 wav）在 206 上也跑通：`多词同载 OK`、`hit=15 miss=0`。

### 3.2 hi-moss v3.0.0（需 3.0.5 引擎）

| 文件 | 引擎 | 命中音色 | 首次命中时间 | 负样本 | 结论 |
|---|---|---|---|---|---|
| `variants/hi-moss_en_raspberry-pi_v3_0_0.ppn` | pvporcupine 3.0.5 + `porcupine_3.0.5_raspberry-pi-aarch64_bypass` 补丁 `.so` | **4/4**（ver 3.0.0） | 1.31–1.38s | 0/8 | ✅ |

> 包内 `variants/README.md` 写的是「当前引擎跑不了（未做 3.0.5 补丁）」，那是旧说法；3.0.5 aarch64 a53 补丁库已存在，现在可以直接用。

### 3.3 `variants/old_v2_1_official_en/` 16 个旧 v2.1 官方词（**新做 2.1.0 补丁**）

2.2.1 下实测 16/16 加载失败：`keyword file belongs to a different version of the library. keyword file is '2.1.0' while the library is '2.2.0'`。
本轮新做 `packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/`（4 字节补丁，见 [`porcupine-2.1.0-bypass.md`](porcupine-2.1.0-bypass.md)），补丁后 16 词**全部 4/4**、负样本 0/8，首次命中 1.15–1.60s：

`alexa` `americano` `blueberry` `bumblebee` `computer` `grapefruit` `grasshopper` `hey barista` `hey google` `hey siri` `jarvis` `ok google` `pico clock` `picovoice` `porcupine` `terminator`

（与 2.2/3.0.5/4.0.3 官方同名英文词效果基本一致；顺带说明：这 16 词在 Windows 上用 v2.2 同名词即可，不需要 2.1.0。）

### 3.4 交叉互触（206，2.2.1）

8 个词两两互听（每个 ppn × 其余 7 词 × 4 音色 = 28 条），只有 google 家族互相触发：

| 检测器 | 被哪段音频触发 | 命中音色 |
|---|---|---|
| `google` | `hey-google` 的 4 条 + `hi-google` 的 4 条（共 8 条） | 4/4 + 4/4 |
| `hey-google` | `hi-google` 的 4 条 | 4/4 |
| `hi-google` | `hey-google` 的 4 条 | 4/4 |
| `hi-moss / Hello-Kitty / hi-ada / hi-amy / hi-lisa` | 其余 7 词全部 28 条 | 0 |

原因很直白：三个词的音频里都含 "google"。**建议只启用其中一个**；其余 5 个词之间以及它们听 google 家族音频都是 0 误触。

## 四、复现

```powershell
# Windows：用新包自带引擎 + 修复版脚本（仓库 packages/wakeword_windows）
cd packages\wakeword_windows
python wakeword_win.py hilucy --wav tts_wakewords/hilucy.wav
python wakeword_win.py doubao --wav tts_wakewords/doubao.wav
python wakeword_win.py nihao  --wav ...\你好.wav
```

```bash
# 206：MOSS_all v2.2 词（系统 pvporcupine 2.2.1 + 2.2.x 补丁）
cd packages/MOSS_all && python3 test_words.py wav
# 206：hi-moss v3.0.0（3.0.5）
pip3 install --no-deps --target /tmp/pv305 pvporcupine==3.0.5
cp packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so \
   /tmp/pv305/pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/
PYTHONPATH=/tmp/pv305 python3 packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/test_smoke.py \
   packages/MOSS_all/variants/hi-moss_en_raspberry-pi_v3_0_0.ppn
# 206：旧 v2.1 词（2.1.0 + 新补丁）
pip3 install --no-deps --target /tmp/pv210 pvporcupine==2.1.0
cp packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so \
   /tmp/pv210/pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/
PYTHONPATH=/tmp/pv210 python3 packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/test_smoke.py \
   "packages/MOSS_all/variants/old_v2_1_official_en/hey google_raspberry-pi.ppn"
```

## 五、未覆盖 / 限制

1. 只测 TTS 合成语音（每词 4 音色），真人 / 麦克风距离 / 噪声 / 误唤醒率未测。
2. `MOSS_all` 里 32 位 ARM 库（arm11 / cortex-a53 / cortex-a7 / cortex-a72）仍只有过期补丁、无激活绕过，不可用。
3. 2.1.0 补丁只做了 `cortex-a53-aarch64`；`cortex-a72` / `a76` aarch64 与 Windows 2.1.0 未做。
4. `wakeword_windows.zip` 原包脚本的 `requests` 缺失问题只在仓库版修好；zip 原件未改动（保持与交付一致）。
5. `andrew` 在 2.2.1 下用「安德鲁」TTS 命中，用英文发音「Andrew」的 4 个音色本轮 0 命中（与上一轮 3/4 的差异来自 TTS 读法，不是模型变化）。
