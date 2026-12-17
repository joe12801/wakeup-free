# Windows 绿色版唤醒词（wakeword_windows）

对应包：`packages/wakeword_windows/`（包内另有完整说明：`README_windows唤醒.md`）

> 在 Windows 上直接跑唤醒词：**不用装 pvporcupine、不用 pip 任何东西**（接麦克风才需要 `pyaudio`）。
> 自带 2.2.1、3.0.5、4.0.3 三份已绕过激活的引擎，纯绿色目录，不想要直接删。
> 2026-12-18 已同步新版 `wakeword_windows.zip`：新增 `hi-lucy` 与 4 个官方中文 v4 词（你好 / 咖啡 / 水饺 / 豪猪），以及 16 条新 TTS 样本。
> 逐词逐音色实测见 [`moss-ww-report.md`](moss-ww-report.md) §二。

## 包内结构

```
wakeword_win.py        主程序：麦克风监听 / wav 测试 / 预设
run.bat                双击入口（= python wakeword_win.py %*）
ppn/
    xiaoqi_zh_windows_v2_2_0.ppn        小七（中文 v2.2）
    hey-google_en_windows_v2_2_0.ppn    hey google（英文 v2.2）
    hi-lucy_en_windows_v2_2_0.ppn       hi lucy（英文 v2.2，新增）
    nihaodoubao_zh_windows_v4_0_0.ppn   你好豆包（中文 v4）
    你好_windows.ppn / 咖啡_windows.ppn / 水饺_windows.ppn / 豪猪_windows.ppn  官方中文 v4（新增）
    porcupine_params_zh_v2_2.pv         中文参数（2.2）
    porcupine_params_zh_v4.pv           中文参数（4.x）
engines/2.2.1/pvporcupine/   2.2.1 引擎（激活绕过 DLL，仅保留 Windows 所需；v2.2 词用）
engines/3.0.5/pvporcupine/   3.0.5 引擎（激活绕过 DLL；v3 词必须用它）
engines/4.0.3/pvporcupine/   4.0.3 引擎（激活绕过 DLL；v4 词必须用它）
tts_wakewords/                测试样本（TTS 合成的 16k wav，26 条）
```

## ⚠️ 新版 zip 原版脚本的一个坑（仓库版已修）

2026-12-18 的 `wakeword_windows.zip` 里 `wakeword_win.py` **漏了 4.0.x 的 `requests` 占位模块**：4.0.3 版 `pvporcupine` 在 import 时会 `import requests`，所以没装 `requests` 的机器上：
- `xiaoqi / heygoogle / hilucy / porcupine`（2.2.1 引擎）正常；
- `doubao / nihao / kafei / shuijiao / haozhu`（4.0.3 引擎）直接 `ModuleNotFoundError: No module named 'requests'` 崩掉。

底层引擎和 `.ppn` 本身没问题（注入占位后 8 个 `.ppn` 全部 4/4 命中）。**仓库版 `wakeword_win.py` 已补回占位模块**，并保留了原来的 3.0.5 引擎与 v3 预设；如果直接用 zip 原件，`py -m pip install requests` 也能解决。

## 用法

```powershell
cd packages\wakeword_windows
py -m pip install pyaudio                            # 只有接麦克风才需要

python wakeword_win.py                               # 默认 xiaoqi（小七，2.2.1）
python wakeword_win.py heygoogle                     # hey google（2.2.1）
python wakeword_win.py hilucy                        # hi lucy（2.2.1）
python wakeword_win.py andrew                        # andrew（2.2.1）
python wakeword_win.py porcupine                     # 内置 porcupine（2.2.1）
python wakeword_win.py doubao                        # 你好豆包（4.0.3）
python wakeword_win.py nihao                         # 你好（4.0.3）
python wakeword_win.py kafei                         # 咖啡（4.0.3）
python wakeword_win.py shuijiao                      # 水饺（4.0.3）
python wakeword_win.py haozhu                        # 豪猪（4.0.3）
python wakeword_win.py zaijianba                     # 再见吧（4.0.3）
python wakeword_win.py zaozhongwan                   # 早中晚（4.0.3）
python wakeword_win.py xiaohuatuo                    # 小华佗（3.0.5）
python wakeword_win.py beibei                        # 你好北北（3.0.5）
python wakeword_win.py zhushou                       # 助手（3.0.5）

# 不接麦自检（命中返回码 0，无命中返回码 2）
python wakeword_win.py xiaoqi    --wav tts_wakewords/xiaoqi.wav
python wakeword_win.py hilucy    --wav tts_wakewords/hilucy.wav
python wakeword_win.py doubao    --wav tts_wakewords/doubao.wav
python wakeword_win.py haozhu    --wav tts_wakewords/haozhu.wav
```

常用参数：`--wav 文件`、`--device N`（先 `--list-devices`）、`--seconds N`、`--exit-on-hit`、
`--ppn/--model/--engine 2.2.1|3.0.5|4.0.3`（自定义词）、`--no-quiet`（显示 2.2.1 的激活失败日志）。

> 本目录自带的预设：`xiaoqi / heygoogle / hilucy / doubao / nihao / kafei / shuijiao / haozhu / porcupine`。
> `andrew / beibei / zhushou / xiaohuatuo / zaijianba / zaozhongwan` 这 6 个指向仓库的 `../zh_wakewords/...`，单独拷贝本目录时不存在，忽略即可。

命中时打印 `我听到了！(keyword_idx=0, t=...)`。

## 换成自己的词

- Windows 的 v2.2.0 `.ppn`（英文不用 model；中文加 `--model ppn\porcupine_params_zh_v2_2.pv`）：
  `python wakeword_win.py --ppn D:\xxx\我的词_zh_windows_v2_2_0.ppn --model ppn\porcupine_params_zh_v2_2.pv --engine 2.2.1`
- v3 的 `.ppn` 必须走 3.0.5：`--engine 3.0.5 --ppn X.ppn --model ..\zh_wakewords\v3_windows\porcupine_params_zh.pv`
- v4 的 `.ppn` 必须走 4.0.3：`--engine 4.0.3 --ppn X.ppn --model ppn\porcupine_params_zh_v4.pv`
- 只能用 **windows** 平台的 `.ppn`（树莓派的 `.ppn` 解不开，会报 `incorrect format`）。

## 实测记录（2026-12-18 · 本机 Windows，Python 3.13，无系统 pvporcupine / 无 requests）

### 8 个 `.ppn`（edge-tts 4 音色 + 8 条负样本，灵敏度 0.5）

| 预设 | `.ppn` | 引擎（version） | 命中 | 首次命中 | 负样本 |
|---|---|---|---|---|---|
| xiaoqi | `xiaoqi_zh_windows_v2_2_0.ppn` + zh_v2_2 | 2.2.1 (2.2.0) | **4/4** | 1.15–1.44s | 0/8 |
| heygoogle | `hey-google_en_windows_v2_2_0.ppn` | 2.2.1 | **4/4** | 1.31–1.41s | 0/8 |
| hilucy | `hi-lucy_en_windows_v2_2_0.ppn` | 2.2.1 | **4/4** | 1.31–1.47s | 0/8 |
| doubao | `nihaodoubao_zh_windows_v4_0_0.ppn` + zh_v4 | 4.0.3 (4.0.0) | **4/4** | 1.44–1.66s | 0/8 |
| nihao | `你好_windows.ppn` + zh_v4 | 4.0.3 | **4/4** | 1.15–1.31s | 0/8 |
| kafei | `咖啡_windows.ppn` + zh_v4 | 4.0.3 | **4/4** | 1.06–1.25s | 0/8 |
| shuijiao | `水饺_windows.ppn` + zh_v4 | 4.0.3 | **4/4** | 1.31–1.44s | 0/8 |
| haozhu | `豪猪_windows.ppn` + zh_v4 | 4.0.3 | **4/4** | 1.09–1.31s | 0/8 |

- 2.2.1 引擎内置 16 英文词：**全部 4/4**（1.15–1.60s）。
- 4.0.3 引擎内置 16 英文词：**全部 4/4**（1.15–1.60s）。
- 中文 6 词交叉互听（xiaoqi / doubao / nihao / kafei / shuijiao / haozhu 两两）：**0 误触**；`heygoogle ↔ hilucy` 互听 0。

### 脚本自带 `--wav` 模式逐个验 15 个预设（仓库修复版，均 `[HIT]`、RC=0）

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

反例：`xiaoqi ← porcupine.wav`、`hilucy ← Hello-Kitty.wav`、`doubao ← 英文长句`、`haozhu ← 中文长句` 均 `hits=0`、RC=2。
`andrew` 用英文 "Andrew" TTS 本轮 0 命中、用中文「安德鲁」命中（TTS 读法差异，不是模型变化）。

说明：

- 2.2.1 激活失败时 DLL 会往 stdout 缓冲里写一行 `[ERROR] This version of Picovoice software is no longer supported...`（进程退出时才冲出来）；`wakeword_win.py` 默认静音它（`--no-quiet` 可看），不影响识别。
- 只用 TTS 合成语音验证了「能检出」；**真人麦克风距离 / 环境噪声下的灵敏度未测**。
- 预设 `doubao` 等 4.0.3 预设需要 4.0.3 附带的 `pv_ypu_impl_cuda_porcupine.dll`（已带，是 4.0.3 DLL 的依赖）。
- 本包不改系统里的 pvporcupine。
- 全部 9 个中文 `.ppn` + 内置 16 英文词 × 4 音色的上一轮逐词测试见 [`wakeword-test-report.md`](wakeword-test-report.md)。
