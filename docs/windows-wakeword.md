# Windows 绿色版唤醒词（wakeword_windows）

对应包：`packages/wakeword_windows/`（包内另有完整说明：`README_windows唤醒.md`）

> 在 Windows 上直接跑唤醒词：**不用装 pvporcupine、不用 pip 任何东西**（接麦克风才需要 `pyaudio`）。
> 自带 2.2.1、3.0.5、4.0.3 三份已绕过激活的引擎，纯绿色目录，不想要直接删。

## 包内结构

```
wakeword_win.py        主程序：麦克风监听 / wav 测试 / 预设
run.bat                双击入口（= python wakeword_win.py %*）
ppn/
    xiaoqi_zh_windows_v2_2_0.ppn        小七（中文 v2.2）
    hey-google_en_windows_v2_2_0.ppn    hey google（英文 v2.2）
    nihaodoubao_zh_windows_v4_0_0.ppn   你好豆包（中文 v4）
    porcupine_params_zh_v2_2.pv         中文参数（2.2）
    porcupine_params_zh_v4.pv           中文参数（4.x）
engines/2.2.1/pvporcupine/   2.2.1 引擎（激活绕过 DLL，仅保留 Windows 所需；v2.2 词用）
engines/3.0.5/pvporcupine/   3.0.5 引擎（激活绕过 DLL；v3 词必须用它）
engines/4.0.3/pvporcupine/   4.0.3 引擎（激活绕过 DLL；v4 词必须用它）
tts_wakewords/                测试样本（系统 TTS 合成的 16k wav）
```

## 用法

```powershell
cd packages\wakeword_windows
py -m pip install pyaudio                            # 只有接麦克风才需要

python wakeword_win.py                               # 默认 xiaoqi（小七）
python wakeword_win.py heygoogle                     # hey google
python wakeword_win.py doubao                        # 你好豆包（4.0.3 引擎）
python wakeword_win.py zaijianba                     # 再见吧（4.0.3 引擎）
python wakeword_win.py xiaohuatuo                    # 小华佗（3.0.5 引擎）
python wakeword_win.py beibei                        # 你好北北（3.0.5 引擎）
python wakeword_win.py andrew                        # andrew（2.2.1 引擎）
python wakeword_win.py porcupine                     # 内置 porcupine

# 不接麦自检（命中返回码 0，无命中返回码 2）
python wakeword_win.py xiaoqi    --wav tts_wakewords/xiaoqi.wav
python wakeword_win.py heygoogle --wav tts_wakewords/heygoogle2.wav
python wakeword_win.py doubao    --wav tts_wakewords/doubao.wav
python wakeword_win.py porcupine --wav tts_wakewords/porcupine.wav
```

常用参数：`--wav 文件`、`--device N`（先 `--list-devices`）、`--seconds N`、`--exit-on-hit`、
`--ppn/--model/--engine`（自定义词）、`--no-quiet`（显示 2.2.1 的激活失败日志）。

> 4.0.3 的 `pvporcupine` 在 import 时会 `import requests`；`wakeword_win.py` 已内置无 requests 时的占位模块，
> 所以绿色目录不用装 requests。`tools/test_wav.py` 同样内置了占位。

命中时打印 `我听到了！(keyword_idx=0, t=...)`。

## 换成自己的词

- Windows 的 v2.2.0 `.ppn`（英文不用 model；中文加 `--model ppn\porcupine_params_zh_v2_2.pv`）：
  `python wakeword_win.py --ppn D:\xxx\我的词_zh_windows_v2_2_0.ppn --model ppn\porcupine_params_zh_v2_2.pv --engine 2.2.1`
- v3 的 `.ppn` 必须走 3.0.5：`--engine 3.0.5 --ppn X.ppn --model ..\zh_wakewords\v3_windows\porcupine_params_zh.pv`
- v4 的 `.ppn` 必须走 4.0.3：`--engine 4.0.3 --ppn X.ppn --model ppn\porcupine_params_zh_v4.pv`
- 只能用 **windows** 平台的 `.ppn`（树莓派的 `.ppn` 解不开，会报 `incorrect format`）。

## 实测记录（2026-12-18 · 本机 Windows）

> 全部 9 个中文 `.ppn` + 内置 16 英文词 × 4 音色的逐词测试见 [`../docs/wakeword-test-report.md`](../docs/wakeword-test-report.md)。

| 预设 | 引擎 | 测试 wav | 结果 |
|---|---|---|---|
| xiaoqi | 2.2.1 (ver 2.2.0) | `tts_wakewords/xiaoqi.wav`（TTS 念「小七」） | `[HIT] frame=26 t=0.83s` |
| heygoogle | 2.2.1 | `tts_wakewords/heygoogle2.wav` | `[HIT] frame=27 t=0.86s` |
| doubao | 4.0.3 (ver 4.0.0) | `tts_wakewords/doubao.wav`（「你好豆包」） | `[HIT] frame=42 t=1.34s` |
| porcupine | 2.2.1 | `tts_wakewords/porcupine.wav` | `[HIT] frame=30 t=0.96s` |
| xiaoqi（反例） | 2.2.1 | `tts_wakewords/porcupine.wav` | 0 命中，RC=2 |
| 麦克风 | 2.2.1 | 默认输入设备 `--seconds 2` | 正常开流/读帧/退出，RC=0 |

说明：

- 2.2.1 激活失败时 DLL 会往 stdout 缓冲里写一行 `[ERROR] This version of Picovoice software is no longer supported...`（进程退出时才冲出来）；`wakeword_win.py` 默认静音它（`--no-quiet` 可看），不影响识别。
- 只用 TTS 合成语音验证了「能检出」；**真人麦克风距离 / 环境噪声下的灵敏度未测**。
- 预设 `doubao` 需要 4.0.3 附带的 `pv_ypu_impl_cuda_porcupine.dll`（已带，是 4.0.3 DLL 的依赖）。
- 本包不改系统里的 pvporcupine。
