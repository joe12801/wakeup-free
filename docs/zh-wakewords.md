# 中文唤醒词（.ppn）收集

对应包：`packages/zh_wakewords/`

每个 `.ppn` 是「唤醒词 + 平台 + 版本」三合一：**版本必须与 pvporcupine 小版本匹配，平台必须与运行机器匹配**。
中文词还必须带同版本的 `porcupine_params_zh.pv`（`model_path=`）。

## 文件清单（按 SDK 版本分组）

### v4_windows/ — pvporcupine 4.0.3（配 4.0.3 绕过库）

| 文件 | 唤醒词 | 大小 |
|---|---|---|
| 你好豆包_zh_windows_v4_0_0.ppn | 你好豆包 | 17,860 |
| 再见吧_zh_windows_v4_0_0.ppn | 再见吧 | 14,592 |
| 早中晚_zh_windows_v4_0_0.ppn | 早中晚 | 15,648 |
| porcupine_params_zh.pv | 中文参数（头 `porcupine4.0.0`） | 986,339 |

### 官方 v4 中文词（收藏在 `packages/official_ppn_2026-12-18/`，✅ 已实测）

| 唤醒词 | Windows（`windows/zh/`） | 树莓派（`raspberry-pi/zh/`） | 实测（4 音色，灵敏度 0.5） |
|---|---|---|---|
| 你好 | 你好_windows.ppn | 你好_raspberry-pi.ppn | Windows 4/4；树莓派 4/4 |
| 咖啡 | 咖啡_windows.ppn | 咖啡_raspberry-pi.ppn | Windows 4/4；树莓派 4/4 |
| 水饺 | 水饺_windows.ppn | 水饺_raspberry-pi.ppn | Windows 4/4；树莓派 4/4 |
| 豪猪 | 豪猪_windows.ppn | 豪猪_raspberry-pi.ppn | Windows 4/4；树莓派 4/4 |

中文参数：`official_ppn_2026-12-18/params/porcupine_params_zh.pv`（v4）。Windows 用 4.0.3 绕过库；
树莓派 aarch64 a53 用新增的 `porcupine_4.0.3_raspberry-pi-aarch64_bypass/`。全部 48 + 20 个官方多语言词结果见 [`official-ppn.md`](official-ppn.md)。

### v3_windows/ — pvporcupine 3.0.5（✅ 配 3.0.5 补丁库：`porcupine_3.0.5_windows_bypass/` / `wakeword_windows/engines/3.0.5/`）

| 文件 | 唤醒词 | 大小 |
|---|---|---|
| 小华佗_zh_windows_v3_0_0.ppn | 小华佗 | 13,008 |
| 助手_zh_windows_v3_0_0.ppn | 助手 | 9,212 |
| 你好-北北_zh_windows_v3_0_0.ppn | 你好北北 | 16,836 |
| porcupine_params_zh.pv | 中文参数（头 `porcupine3.0.0`） | 986,339 |

外部（未收录）：WinAssistant 自带的 `小智.ppn`（Windows 平台 v3.0.0，4,196 字节）+ 同名 `porcupine_params_zh.pv`（头 `porcupine3.0.0`），已在 Windows 3.0.5 实测 7 音色单念 7/7、句内 2/2，近音「小志」误触发 1 次；CC10（Android 2.2.1）与 206（aarch64 3.0.5）因平台/版本不符不可直接加载。详见 [`winassistant-xiaozhi-ppn.md`](winassistant-xiaozhi-ppn.md)。

外部（未收录）：VoiceXiaoai（语音小爱）自带的 `Wakeup.ppn`（Windows 平台 v3.0.0，17,860 字节）+ `porcupine_params_zh.pv`（头 `porcupine3.0.0`），唤醒词为 **「你好小爱」**；Windows 3.0.5 下 7 音色单念 7/7、句内 8/8，负样本 0 误触，但近音「你好小艺」「你好小艾」3/3、「你好小海」1/3 误触；原程序自带 3.0.0 库 + 内置 AccessKey 已 `Forbidden`，206 aarch64 与 CC10 不可用。详见 [`voicexiaoai-wakeup-ppn.md`](voicexiaoai-wakeup-ppn.md)。

### v3_raspberry-pi/ — pvporcupine 3.0.5（✅ 树莓派 aarch64 a53 配 `porcupine_3.0.5_raspberry-pi-aarch64_bypass/`）

| 文件 | 唤醒词 | 说明 |
|---|---|---|
| 可莉可莉_zh_raspberry-pi_v3_0_0.ppn | 可莉可莉 | |
| 派蒙_zh_raspberry-pi_v3_0_0.ppn | 派蒙 | |
| 蛋卷_zh_raspberry-pi_v3_0_0.ppn | 蛋卷 | |
| 魔镜_zh_raspberry-pi_v3_0_0.ppn | 魔镜 | |
| 派蒙派蒙_zh_linux_v3_0_0.ppn | 派蒙派蒙 | **linux** 平台（仅 Linux x86_64） |

### v2_2_0/ — pvporcupine 2.2.x（配 2.2.x 绕过库）

| 文件 | 唤醒词 | 说明 |
|---|---|---|
| andrew_zh_windows_v2_2_0.ppn | andrew | 12,216 字节 |
| porcupine_params_zh.pv | 中文参数（头 `porcupine2.2.0`） | 986,339 |

其它 v2.2 词（`xiaoqi_zh_windows_v2_2_0`、`qi_zh_windows_v2_2_0`）见 `packages/wakeword_windows/ppn/` 与 `packages/legacy/`。

## 当前可用性

| 版本 | 需要的 SDK | 现状 |
|---|---|---|
| v4 | 4.0.3 | ✅ 可用：Windows + `packages/porcupine_4.0.3_windows_bypass/`（或直接 `wakeword_windows` 的 `doubao` / `zaijianba` / `zaozhongwan` 预设）；**树莓派 aarch64 a53** + `packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass/`（2026-12-18 新增）。官方中文 4 词（你好 / 咖啡 / 水饺 / 豪猪）Windows 与树莓派均 4/4 命中 |
| v2.2 | 2.2.1 | ✅ 可用：Windows + 2.2.1 绕过库（`wakeword_windows` 的 `xiaoqi` / `andrew` 预设已实测命中） |
| v3 | 3.0.5 | ✅ 可用（2026-12-18 新增 3.0.5 补丁）：Windows x64 用 `porcupine_3.0.5_windows_bypass/`（或 `wakeword_windows` 的 `xiaohuatuo` / `zhushou` / `beibei` 预设）；树莓派 aarch64 a53 用 `porcupine_3.0.5_raspberry-pi-aarch64_bypass/`（可莉可莉 / 派蒙 / 蛋卷 / 魔镜 实测命中）。<br>⚠️ `派蒙派蒙_zh_linux_v3_0_0.ppn` 是 linux x86_64 平台，未做补丁、未测 |

## 用法示例（v4 Windows，已绕过）

```python
import pvporcupine

handle = pvporcupine.create(
    access_key="x",                       # 4.0.3 补丁版不校验
    keyword_paths=[r"packages\zh_wakewords\v4_windows\你好豆包_zh_windows_v4_0_0.ppn"],
    model_path=r"packages\zh_wakewords\v4_windows\porcupine_params_zh.pv",
    sensitivities=[0.5],
)
print(handle.sample_rate, handle.frame_length)   # 16000 512
# idx = handle.process(frame)  # -1 未命中；>=0 命中第几个词
handle.delete()
```

要点：

1. **中文必须传 `model_path=`** 指向同版本的 `porcupine_params_zh.pv`（否则报 language 不匹配）。
2. **版本必须一致**：v4 配 4.0.3、v3 配 3.0.5、v2.2 配 2.2.x；错配报
   `Keyword file (.ppn) file belongs to a different version of the library. File is 'X' while library is 'Y'`。
3. **平台必须一致**：`_windows_` 只能 Windows 用，`_raspberry-pi_` 树莓派用，`_linux_` 只 Linux x86_64。
4. 树莓派 v3 文件需要 v3 的 `porcupine_params_zh.pv`（`v3_windows/porcupine_params_zh.pv` 通用，不分平台）。
5. 中文 v2.2 在树莓派上的词（`.ppn` 带 `_raspberry-pi_`）目前没有收集到；手头的 `andrew` 等是 `_windows_`，树莓派库解不开。
6. 全部 v3/v4/v2.2 Windows 词与 4 个树莓派 v3 词的逐词实测结果见 [`wakeword-test-report.md`](wakeword-test-report.md)。
