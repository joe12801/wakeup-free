# WinAssistant 自带中文唤醒词「小智」验证（2026-12-18）

> 对象：`WinAssistant-main/model/小智.ppn` + `porcupine_params_zh.pv`（外部提供，**未收录**进本仓库）
> 结论：文件有效、能识别；但它是 **Windows 平台、Porcupine v3.0.0** 的 `.ppn`，仅 Windows `pvporcupine 3.0.5`（补丁引擎）能加载，**不能直接用于 CC10（Android 2.2.1）或 206（Linux aarch64 3.0.5）**。

## 文件指纹

| 文件 | 大小 | SHA256 |
|---|---|---|
| `小智.ppn` | 4,196 字节 | `eee38dd0be658996168b4a69e02d04263bc33f3069d7de42f5b58c3d287ee5f1` |
| `porcupine_params_zh.pv` | 986,339 字节（头 `porcupine3.0.0`） | `9e8fa4a7d939a91a400fe31910443dce41ea33a56daf89c9193e625f4aa84f85` |

中文唤醒词必须配同版本 `porcupine_params_zh.pv`（`model_path=`），缺一不可。

## 一、版本 / 平台判定（`create()` 加载）

| 环境 | 结果 |
|---|---|
| **Windows x64 · pvporcupine 3.0.5**（补丁引擎 `engines/3.0.5`） | ✅ `CREATE_OK`，16000 Hz / 512 帧 / 版本 **3.0.0** |
| Windows x64 · 2.2.1 引擎 | ❌ `keyword file is 3.0.0 while the library is 2.2.0` |
| Windows x64 · 4.0.3 引擎 | ❌ `file is 3.0.0 while library is 4.0.0` |
| **CC10**（AILABS_S3，Android 8.1，armeabi-v7a）· Android 2.2.1 补丁库 | ❌ `INIT_ERR`；`[ERROR] keyword file has incorrect format or belongs to a different platform` |
| **206**（aarch64，CPU part `0xd03`）· 3.0.5 树莓派 aarch64 补丁库 | ❌ `file has incorrect format or belongs to a different platform` |

→ 文件头/行为一致表明：`小智.ppn` 为 **v3.0.0 格式、Windows 平台**自定义中文词；`.ppn` 与「唤醒词 + 平台 + 版本」强绑定，**不可跨平台或跨版本转换**。

## 二、Windows 3.0.5 识别实测（本机）

- 音频：edge-tts 合成，16 kHz 单声道 16-bit wav；默认灵敏度 0.5；`frame_length=512`（32 ms/帧），任意帧 `process() >= 0` 记为命中。
- 测试与被测文件同目录复制后运行，**不改动原始文件**。

| 类别 | 样本 | 命中 |
|---|---|---|
| 单念「小智」 | 7 个中文音色：Xiaoxiao / Yunxi / Yunyang / Xiaoyi / Yunjian / liaoning-Xiaobei / shaanxi-Xiaoni | **7/7** |
| 句内「小智」 | 「小智，今天天气怎么样？」（Xiaoxiao）、「小智，帮我放首歌吧」（Yunxi） | **2/2** |
| 负样本 | 小七、小志、小杰、今天天气怎么样？、给我放首歌（5 条） | **1/5 误触**（仅「小志」）；其余 0 |
| 灵敏度扫描 | 0.3 / 0.5 / 0.7 三档 | 正例均 7/7 + 2/2；负样本均只有「小志」1 次误触（灵敏度不影响该近音误触） |

## 三、给 CC10 用中文「小智」需要什么

1. **重新生成 Android 平台的 ppn**：在 Picovoice Console 用同一个词「小智」重新导出、平台选 **Android**（版本随 SDK 选 v3.0.x；旧 Windows 文件无法转换）。
2. **升级 CC10 的 Porcupine 库**：当前 CC10 精简便装在用 `porcupine-android 2.2.1` 补丁库（内置英文词 `hey_google.ppn`）；要跑 v3.0.0 的 ppn，需换用 Android 版 Porcupine **3.0.x**（Maven `ai.picovoice:porcupine-android` 有 3.0.0 ~ 3.0.3，latest 4.0.2），并为该版本补做激活绕过补丁（目前只做了 2.2.1 Android 补丁，3.0.x Android 未做）。
3. 不折腾的话维持现状：CC10 继续用内置英文词 `hey_google.ppn`（已验证 3/3 命中）。

## 四、复现

```bash
cd packages/wakeword_windows
# 3.0.5 引擎 + 指定 ppn/模型（示例路径按实际放）
python wakeword_win.py --engine 3.0.5 ^
    --ppn "C:\Users\Administrator\Downloads\WinAssistant-main\model\小智.ppn" ^
    --model "C:\Users\Administrator\Downloads\WinAssistant-main\model\porcupine_params_zh.pv"
```

批量离线判定（任意 wav）：

```python
import sys, os
sys.path.insert(0, r"packages/wakeword_windows")
import wakeword_win as W

ppn = r"C:\Users\Administrator\Downloads\WinAssistant-main\model\小智.ppn"
model = r"C:\Users\Administrator\Downloads\WinAssistant-main\model\porcupine_params_zh.pv"
h = W.build("3.0.5", ppn=ppn, model=model)
print(h.version, h.sample_rate, h.frame_length)   # 3.0.0 16000 512
for wav in [r"D:\audio\小智.wav"]:
    hits = 0
    for fr in W.wav_frames(wav, h.frame_length, h.sample_rate):
        if h.process(fr) >= 0:
            hits += 1
    print(os.path.basename(wav), hits)
h.delete()
```

## 五、说明与限制

- 以上为正例/负样本 TTS 合成验证，**真人、远场、噪声环境未测**；TTS 与真人音色差异可能影响命中率/误唤醒率。
- 「小志」为近音负样本，TTS 下 3 个灵敏度均会误触发 1 次，真实使用中需留意。
- 验证在 Windows 本机、206（192.168.2.206，aarch64，临时目录测试）和 CC10（192.168.2.230，Android 8.1，临时目录 `app_process` 测试）完成；**未改动** WinAssistant、CC10 App 或 206 服务，验证后临时文件已清理。
