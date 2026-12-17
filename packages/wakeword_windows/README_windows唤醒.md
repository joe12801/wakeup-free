# Windows 唤醒词（Porcupine 本地补丁版）· 2026-12-18

> 在 Windows 上直接跑唤醒词：**不用装 pvporcupine，不用 pip 任何东西（接麦只需 pyaudio）**。
> 引擎是之前打好的补丁版（激活已绕过）：2.2.1 与 4.0.3 各带一份，存在 `engines/` 里。

## 包里有什么

```
wakeword_win.py        主程序：麦克风监听 / wav 测试 / 预设
run.bat                双击入口（= python wakeword_win.py %*）
ppn/
    xiaoqi_zh_windows_v2_2_0.ppn        小七（中文 v2.2）
    hey-google_en_windows_v2_2_0.ppn    hey google（英文 v2.2）
    hi-lucy_en_windows_v2_2_0.ppn       hi lucy（英文 v2.2，Orator 默认唤醒词）
    nihaodoubao_zh_windows_v4_0_0.ppn   你好豆包（中文 v4）
    你好_windows.ppn / 咖啡_windows.ppn / 水饺_windows.ppn / 豪猪_windows.ppn
                                        官方中文 4 词（v4，用 4.0.3 引擎）
    porcupine_params_zh_v2_2.pv         中文参数（2.2）
    porcupine_params_zh_v4.pv           中文参数（4.x）
engines/2.2.1/pvporcupine/   2.2.1 引擎（激活绕过 DLL，仅保留 Windows 所需）
engines/4.0.3/pvporcupine/   4.0.3 引擎（激活绕过 DLL；v4 词必须用它）
tts_wakewords/                测试样本（系统 TTS 合成的 16k wav）
```

## 怎么用

```powershell
# 1) 接麦需要一次 pyaudio（只装一次；用 py 启动器装，run.bat 用的也是 py）
py -m pip install pyaudio

# 2) 进入本目录后（或者直接双击 run.bat /  cmd: run.bat xiaoqi）
python wakeword_win.py                  # 默认 xiaoqi（小七）
python wakeword_win.py heygoogle        # hey google
python wakeword_win.py hilucy           # hi lucy（Orator 默认词；hi lucy / hey lucy 都命中）
python wakeword_win.py doubao           # 你好豆包（4.0.3 引擎）
python wakeword_win.py nihao            # 你好（官方中文；kafei/shuijiao/haozhu 同理）
python wakeword_win.py porcupine        # 内置 porcupine
```

监听中命中会打印 `我听到了！(keyword_idx=0, t=...)`；Ctrl+C 退出。
常用开关：`--wav 文件`（不接麦直接测 wav）、`--device N`（选麦，先 `--list-devices`）、
`--seconds N`（听 N 秒退出）、`--exit-on-hit`、`--ppn/--model/--engine`（自定义词）、
`--no-quiet`（显示 2.2.1 激活失败日志）。

### 不接麦的快速验证（已实测）

```powershell
python wakeword_win.py xiaoqi    --wav tts_wakewords/xiaoqi.wav     # HIT frame=26 t=0.83s
python wakeword_win.py heygoogle --wav tts_wakewords/heygoogle2.wav # HIT frame=27 t=0.86s
python wakeword_win.py hilucy    --wav tts_wakewords/hilucy.wav     # HIT frame=28 t=0.90s
python wakeword_win.py doubao    --wav tts_wakewords/doubao.wav     # HIT frame=42 t=1.34s
python wakeword_win.py porcupine --wav tts_wakewords/porcupine.wav  # HIT frame=30 t=0.96s
python wakeword_win.py xiaoqi    --wav tts_wakewords/porcupine.wav  # 0 命中，返回码 2（反例）
```

wav 模式：命中 → 返回码 0，无命中 → 返回码 2。

### 换成你自己的词

- Windows 的 v2.2.0 `.ppn`（英文不用 model；中文加 `--model ppn/porcupine_params_zh_v2_2.pv`）：
  `python wakeword_win.py --ppn D:\xxx\xiaoqi_zh_windows_v2_2_0.ppn --model ppn\porcupine_params_zh_v2_2.pv --engine 2.2.1`
- v4 的 `.ppn` 必须走 4.0.3：`--engine 4.0.3 --ppn X.ppn --model ppn\porcupine_params_zh_v4.pv`
- 只能用 **windows** 平台的 ppn（树莓派的 .ppn 解不开，会报 incorrect format）。
- **版本要对齐**：`hi-moss_en_windows_v2_1_0.ppn`（Orator 旧目录里的）是 **v2.1.0** 格式，2.2.1 引擎实测加载失败（`keyword file is 2.1.0 while library is 2.2.0`）；Windows 上请用 `hi-lucy` / `hey-google` / `xiaoqi` 这些 v2.2 词。`E:\Orator-main` 的默认唤醒词 `hi-lucy_en_windows_v2_2_0.ppn` 已在 2.2.1 下实测：`hi lucy` / `hey lucy` / 带上下文都 HIT。

## 实测记录（2026-12-18 · 本机 Windows · Python 3.10）

| 预设 | 引擎 | 测试 wav | 结果 |
|---|---|---|---|
| xiaoqi | 2.2.1 (ver 2.2.0) | tts_wakewords/xiaoqi.wav（TTS 念“小七”） | `[HIT] frame=26 t=0.83s` |
| heygoogle | 2.2.1 | tts_wakewords/heygoogle2.wav（“hey google, what is the weather”） | `[HIT] frame=27 t=0.86s` |
| hilucy | 2.2.1 | hilucy.wav / hilucy_slow.wav / hilucy2.wav / heylucy.wav（“hi lucy”/“hey lucy”） | 4/4 HIT（frame 28 / 32 / 27 / 28） |
| hilucy | 2.2.1 | hellokitty2.wav（反例） | 0 命中，RC=2 |
| doubao | 4.0.3 (ver 4.0.0) | tts_wakewords/doubao.wav（“你好豆包”） | `[HIT] frame=42 t=1.34s` |
| porcupine | 2.2.1 | tts_wakewords/porcupine.wav（“porcupine”） | `[HIT] frame=30 t=0.96s` |
| xiaoqi | 2.2.1 | porcupine.wav（反例） | 0 命中，RC=2 |
| 麦克风 | 2.2.1 | 默认输入设备 `--seconds 2` | 正常开流/读帧/退出，RC=0 |

说明：

- 2.2.1 引擎激活失败时 DLL 会往 **stdout 缓冲** 里写一行 `[ERROR] This version of Picovoice software is no longer supported...`（进程退出时才冲出来）；
  `wakeword_win.py` 默认把它静音（退出前把 fd1 指到 NUL），`--no-quiet` 可看。它不是报错，不影响识别。
- 只用系统 TTS 合成语音验证了“能检出”；**真人麦克风距离/环境噪声下的灵敏度未测**，可自行用 `--device` 换麦试。
- 预设 `doubao` 需要 `engines/4.0.3/lib/windows/amd64/pv_ypu_impl_cuda_porcupine.dll`（已带，是 4.0.3 DLL 的依赖，不是真要用 CUDA）。
- 本包不改系统里的 pvporcupine（纯绿色目录）：不想要了直接删目录即可。

## 原理 / 补丁（详见 `porcupine_new_2026-12-18_bundle.zip` 里各 README）

- 2.2.1：`libpv_porcupine.dll` 文件偏移 `0x99AE` `85 C0 0F 85 9F 00 00 00` → `E9 86 FB FF FF 90 90 90`（激活返回后直接跳成功收尾）。
- 4.0.3：`libpv_porcupine.dll` 文件偏移 `0xD0C1` `0F 84 3B FA FF FF` → `E9 3C FA FF FF 90`（同上）。
- 旧 AccessKey 已被服务端停用，补丁版对 key 的要求只剩“格式合法”（32 字节 base64；脚本里用的就是旧 key）。
