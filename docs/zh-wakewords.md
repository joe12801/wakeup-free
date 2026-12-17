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

### v3_windows/ — pvporcupine 3.0.5（⚠️ 暂无绕过库，激活会被拒）

| 文件 | 唤醒词 | 大小 |
|---|---|---|
| 小华佗_zh_windows_v3_0_0.ppn | 小华佗 | 13,008 |
| 助手_zh_windows_v3_0_0.ppn | 助手 | 9,212 |
| 你好-北北_zh_windows_v3_0_0.ppn | 你好北北 | 16,836 |
| porcupine_params_zh.pv | 中文参数（头 `porcupine3.0.0`） | 986,339 |

### v3_raspberry-pi/ — pvporcupine 3.0.5（⚠️ 同上，暂无绕过）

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
| v4 | 4.0.3 | ✅ 可用：Windows + `packages/porcupine_4.0.3_windows_bypass/`（或直接 `wakeword_windows` 的 `doubao` 预设，已实测命中） |
| v2.2 | 2.2.1 | ✅ 可用：Windows + 2.2.1 绕过库（`wakeword_windows` 已实测 `xiaoqi` 命中） |
| v3 | 3.0.5 | ❌ 没有 3.0.5 绕过库；3.0.5 原版调用会被服务端拒（`00000136`）。文件本身没问题，需新 AccessKey 或另做 3.0.5 补丁 |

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
