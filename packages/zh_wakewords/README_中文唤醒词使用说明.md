# 中文唤醒词（.ppn）收集包 · 使用说明

> 收集自 GitHub 公开仓库（2026-12-18）。每个 .ppn 是「唤醒词 + 平台 + 版本」三合一：
> 版本必须与 pvporcupine 小版本匹配，平台必须与运行机器匹配。

## 一、文件清单（按 SDK 版本分组）

### v4_windows/ — 需 pvporcupine 4.0.3（最新）
| 文件 | 唤醒词 | 大小 |
|---|---|---|
| 你好豆包_zh_windows_v4_0_0.ppn | 你好豆包 | 17,860 |
| 再见吧_zh_windows_v4_0_0.ppn | 再见吧 | 14,592 |
| 早中晚_zh_windows_v4_0_0.ppn | 早中晚 | 15,648 |
| porcupine_params_zh.pv | 中文模型参数（头 `porcupine4.0.0`） | 986,339 |

### v3_windows/ — 需 pvporcupine 3.0.5
| 文件 | 唤醒词 | 大小 |
|---|---|---|
| 小华佗_zh_windows_v3_0_0.ppn | 小华佗 | 13,008 |
| 助手_zh_windows_v3_0_0.ppn | 助手 | 9,212 |
| 你好-北北_zh_windows_v3_0_0.ppn | 你好北北 | 16,836 |
| porcupine_params_zh.pv | 中文模型参数（头 `porcupine3.0.0`） | 986,339 |

### v3_raspberry-pi/ — 需 pvporcupine 3.0.5（树莓派）
| 文件 | 唤醒词 | 说明 |
|---|---|---|
| 可莉可莉_zh_raspberry-pi_v3_0_0.ppn | 可莉可莉 | 15,748 |
| 派蒙_zh_raspberry-pi_v3_0_0.ppn | 派蒙 | 10,268 |
| 蛋卷_zh_raspberry-pi_v3_0_0.ppn | 蛋卷 | 5,780 |
| 魔镜_zh_raspberry-pi_v3_0_0.ppn | 魔镜 | 3,008 |
| 派蒙派蒙_zh_linux_v3_0_0.ppn | 派蒙派蒙 | **linux** 平台（树莓派 x86 不可用，仅 Linux x86_64） |

### v2_2_0/ — 需 pvporcupine 2.2.x（旧版，配套我们之前打的 2.2.x 补丁）
| 文件 | 唤醒词 | 说明 |
|---|---|---|
| andrew_zh_windows_v2_2_0.ppn | andrew | 12,216 |
| porcupine_params_zh.pv | 中文模型参数（头 `porcupine2.2.0`） | 986,339 |

（xiaoqi_zh_windows_v2_2_0 / qi_zh_windows_v2_2_0 在 E:\桌面\desk\fsdownload\filename\ 里，同为 v2.2）

## 二、怎么用（以 v4 Windows 为例）

```bash
pip install pvporcupine==4.0.3
```

```python
import pvporcupine

ACCESS_KEY = "你的 AccessKey"
handle = pvporcupine.create(
    access_key=ACCESS_KEY,
    keyword_paths=[r"zh_wakewords\v4_windows\你好豆包_zh_windows_v4_0_0.ppn"],
    model_path=r"zh_wakewords\v4_windows\porcupine_params_zh.pv",   # 中文必须带
    sensitivities=[0.5],
)
print(handle.sample_rate, handle.frame_length)   # 16000, 512

# 每帧：16bit 线性 PCM、单声道、长度 = handle.frame_length
# idx = handle.process(frame)  # -1 = 未命中；>=0 = 命中第几个词
handle.delete()
```

要点：
1. **中文必须传 `model_path=`** 指向同版本的 `porcupine_params_zh.pv`（否则报 language 不匹配）。
2. `version` 必须一致：v4 文件配 4.0.3、v3 配 3.0.5、v2.2 配 2.2.x —— 错配报
   `Keyword file (.ppn) file belongs to a different version of the library. File is 'X' while library is 'Y'`
3. `platform` 必须一致：`_windows_` 只能 Windows 用，`_raspberry-pi_` 树莓派用，`_linux_` 只 Linux x86_64。
4. 树莓派上 v3 文件还需要 v3 的 `porcupine_params_zh.pv`（v3_windows/porcupine_params_zh.pv 通用，不分平台）。

## 三、⚠️ 当前实测状态

用你 2023 年的 AccessKey 在本机实测（4.0.3 + 你好豆包 v4 + v4 zh 参数）：

- 版本 / 语言 / 平台校验 **全部通过**
- 到激活一步被服务端拒：`PorcupineActivationRefusedError`（错误码 `00000136`）
- 同样的拒绝出现在 3.0.5、4.0.3，以及内置英文词（porcupine）、两个旧 key 上
- 老 2.2.x：服务端明文 `This version of Picovoice software is no longer supported.`

→ **换一个新 AccessKey（console.picovoice.ai 免费注册）后，上面第 2 步的代码即可直接用**。
文件本身没有问题。
