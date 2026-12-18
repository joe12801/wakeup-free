# VoiceXiaoai（语音小爱）Wakeup.ppn 中文唤醒词「你好小爱」验证（2026-12-18）

> 对象：`VoiceXiaoai/Wakeup.ppn` + `VoiceXiaoai/porcupine_params_zh.pv`（外部提供，**未收录**进本仓库）
> 结论：文件有效、能识别，**唤醒词是「你好小爱」**（不是「小智」）；它是 **Windows 平台、Porcupine v3.0.0** 的 `.ppn`，仅 Windows `pvporcupine 3.0.5`（补丁引擎）能加载。原程序自带的 3.0.0 库 + 内置 AccessKey 现在报 `Forbidden`；**206（Linux aarch64 3.0.5）与 CC10（Android 2.2.1）不可用**。

## 文件指纹

| 文件 | 大小 | SHA256 |
|---|---|---|
| `Wakeup.ppn` | 17,860 字节 | `72707b15a842aaa110db0473e8db2bc6d6c1d6575a3f0f9be8664ca4b22532c9` |
| `porcupine_params_zh.pv` | 986,339 字节（头 `porcupine3.0.0`） | `9e8fa4a7d939a91a400fe31910443dce41ea33a56daf89c9193e625f4aa84f85` |

中文唤醒词必须配同版本 `porcupine_params_zh.pv`（`model_path=`），缺一不可。

这两个文件来自 `VoiceXiaoai`（「语音小爱设置器 / 语音小爱」绿色目录，2023-10）。其主程序 `main__main__.pyc` 的逻辑：读 `set.ini`（`sensitivities` / `key`，key 为空时用内置默认 AccessKey，前缀 `WlapccaW…`）→ `pvporcupine.create(keyword_paths=['Wakeup.ppn'], model_path='porcupine_params_zh.pv')` → PyAudio 16 kHz 监听 → 命中后调用同目录 `xiaoai.exe`。

## 一、版本 / 平台判定（`create()` 加载）

| 环境 | 结果 |
|---|---|
| **Windows x64 · pvporcupine 3.0.5**（补丁引擎 `engines/3.0.5`） | ✅ `CREATE_OK`，16000 Hz / 512 帧 / 版本 **3.0.0** |
| Windows x64 · 原程序自带 pvporcupine 3.0.0 库 + 内置 AccessKey | ❌ `Forbidden`（`Picovoice Error 00000136`），**当年的 key 已失效** |
| Windows x64 · 2.2.1 引擎 | ❌ `keyword file is 3.0.0 while the library is 2.2.0` |
| Windows x64 · 4.0.3 引擎 | ❌ `File is 3.0.0 while library is 4.0.0` |
| **206**（aarch64，CPU part `0xd03`）· 3.0.5 树莓派 aarch64 补丁库 | ❌ `Keyword file (.ppn) file has incorrect format or belongs to a different platform` |
| **CC10**（AILABS_S3，Android 8.1，armeabi-v7a）· Android 2.2.1 库 | ❌ 未重复实测：2.2.0 库不认 v3.0.0 的 `.ppn`，且该文件是 Windows 平台 |

→ `Wakeup.ppn` 为 **v3.0.0 格式、Windows 平台**自定义中文词；`.ppn` 与「唤醒词 + 平台 + 版本」强绑定，**不可跨平台或跨版本转换**。

## 二、唤醒词判定：是「你好小爱」，不是「小智」

- 先用已有「小智」样本（7 音色 + 2 句）测：**0/9 命中** → 排除「小智」。
- 再拿 13 个候选词 × 3 音色（Xiaoxiao / Yunxi / Xiaoyi）在 3.0.5 引擎上扫：**只有「你好小爱」命中 3/3**。
  - 未命中候选（0/3 或 0/2）：小爱同学、小爱、小爱小爱、嗨小爱、语音小爱、小爱语音、同学、小智同学、小爱你好、嘿小爱、小爱在吗、小爱帮我。
  - 另外「小爱同学」「小爱」「你好小爱同学」「你好小爱同学，今天天气怎么样？」也都 **0/3**——多一个字或少一个「你好」都不触发，边界很干净。

## 三、Windows 3.0.5 识别实测（本机）

- 音频：edge-tts 合成，16 kHz 单声道 16-bit wav；默认灵敏度 0.5；`frame_length=512`（32 ms/帧），任意帧 `process() >= 0` 记为命中。
- 被测文件只读，未改动。

| 类别 | 样本 | 命中 | 首次命中 |
|---|---|---|---|
| 单念「你好小爱」 | 7 个中文音色：Xiaoxiao / Xiaoyi / Yunjian / Yunxi / Yunyang / liaoning-Xiaobei / shaanxi-Xiaoni | **7/7** | 1.09–1.22 s |
| 句内「你好小爱，…」 | 今天天气怎么样？ / 帮我放首歌吧 / 现在几点了 / 打开客厅的灯（各 Xiaoxiao + Yunxi） | **8/8** | 1.06–1.22 s |

### 负样本 / 近音词（默认灵敏度 0.5）

| 样本（3 音色各 1 条） | 命中 | 说明 |
|---|---|---|
| 你好小艺 | **3/3** | 近音误触（yì / ài） |
| 你好小艾 | **3/3** | 同音误触（ài） |
| 你好小海 | 1/3 | 近音误触（Yunxi 触发） |
| 你好小智 | 0/3 | 「小智」不触发 |
| 你好小冰 / 你好小布 | 0/3 | — |
| 你好小爱同学 / 小爱同学 / 小爱 / 你好 | 0/3 | 边界干净 |
| 你好小爱同学，今天天气怎么样？ | 0/3 | — |
| 今天天气怎么样 / 帮我放首歌吧 | 0/3 | 普通句不误触 |

### 灵敏度扫描（0.3 / 0.5 / 0.7）

| 灵敏度 | 单念 7 音色 | 句内 8 条 | 你好小艺 | 你好小艾 | 你好小海 | 你好小智 |
|---|---|---|---|---|---|---|
| 0.3 | 6/7（Xiaoni 未中） | 8/8 | 1/3 | 3/3 | 1/3 | 0/3 |
| **0.5（建议）** | **7/7** | **8/8** | 3/3 | 3/3 | 1/3 | 0/3 |
| 0.7 | 7/7 | 8/8 | 3/3 | 3/3 | 2/3 | 1/3 |

→ 0.5 最优；0.7 反而让「你好小智」「你好小海」误触变多。

## 四、和原程序的关系

- 原程序是 `cx_Freeze` 打包的 Python 3.10 应用，`lib/pvporcupine` 是 3.0.0 版；`set.ini` 里 `key` 为空时用内置默认 AccessKey。
- 实测该内置 key 在它自带的 3.0.0 库上报 `Forbidden (00000136)` → 原程序现在直接跑不起来（除非填新 key）。
- 想重新用这个唤醒词：把 3.0.5 补丁引擎（`packages/wakeword_windows/engines/3.0.5`）给它，或直接用 `tools/test_wav.py` / `wakeword_win.py` 指到这个 `Wakeup.ppn` + `porcupine_params_zh.pv` 即可。

## 五、复现

```bash
cd wakeup-free
python tools/test_wav.py \
    --engine packages/wakeword_windows/engines/3.0.5 \
    --ppn    "C:\Users\Administrator\Downloads\VoiceXiaoai\Wakeup.ppn" \
    --model  "C:\Users\Administrator\Downloads\VoiceXiaoai\porcupine_params_zh.pv" \
    --wav    你的_16k_单声道_你好小爱.wav
```

启动时应输出：`CREATE_OK sample_rate=16000 frame_length=512 version=3.0.0`。

## 六、说明与限制

- 以上为正例/负样本 TTS 合成验证，**真人、远场、噪声环境未测**；TTS 与真人音色差异可能影响命中率/误唤醒率。
- 近音误触明显：「你好小艺」「你好小艾」在默认灵敏度下 3/3 误触发；「你好小海」1/3。真实环境里手机/电视说这些词可能误唤醒，需留意。
- 验证在 Windows 本机与 206（192.168.2.206，aarch64，临时目录 `/tmp/ww305`，测完已清理）完成；**未改动** VoiceXiaoai 原目录、CC10 App 或 206 服务。
