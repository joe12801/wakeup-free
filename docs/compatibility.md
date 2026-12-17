# 实测记录与兼容性总表

所有结果均为 2026-12-18 实测。测试环境：

- **测试机 A**：Windows 本机，Python 3.10，pvporcupine 2.2.1 / 4.0.3（绿色引擎 4.0.3 另有 3.0.5）
- **测试机 B**：`192.168.2.206`（Armbian，aarch64，CPU part `0xd03` → cortex-a53-aarch64，glibc 2.35），pvporcupine 2.2.1 / 3.0.5 / 4.0.3
- **对照设备**：LX06 小爱音箱 Pro（armv7l 32 位，glibc 2.25）→ 目前跑不了 2.2.x 补丁库

## 1. 总表

| 包 | SDK | 平台 / 架构 | 补丁内容 | 结论 |
|---|---|---|---|---|
| `wakeword_windows` | 2.2.1 | Windows x64 | 过期 + 激活绕过 | ✅ 真实语音命中（小七 / hey google / porcupine） |
| `wakeword_windows` | 4.0.3 | Windows x64 | 激活绕过 | ✅ 真实语音命中（你好豆包 v4） |
| `porcupine_2.2.x_activation_bypass` | 2.2.1 | Linux aarch64 `cortex-a53-aarch64` | 过期 + 激活绕过 | ✅ 206 真机：Hi Moss 5 种音色全命中 |
| `porcupine_2.2.x_activation_bypass` | 2.2.1 | Linux aarch64 `cortex-a72-aarch64` | 过期 + 激活绕过 | ⚠️ 仅静态核对，未上真机 |
| `porcupine_2.2.x_activation_bypass` | 2.2.1 | Windows x64（2.2.1 DLL） | 过期 + 激活绕过 | ✅ create / process(静音) / delete 通过；真实语音见 `wakeword_windows` |
| `porcupine_4.0.3_windows_bypass` | 4.0.3 | Windows x64 | 激活绕过（6 字节） | ✅ create / process 20 帧 / delete 通过；官方 48 词加载 48/48、42 词全音色命中 |
| `porcupine_4.0.3_raspberry-pi-aarch64_bypass` | 4.0.3 | Linux aarch64 · cortex-a53-aarch64 | 激活绕过（新增，4 字节） | ✅ 新增（206 实机）：官方 v4 树莓派 20 词（en 16 + zh 4）全部 4/4、负样本 0 |
| `official_ppn_2026-12-18`（Windows 48 词） | 4.0.3 | Windows x64 | 配 4.0.3 Windows 绕过库 | ✅ 48/48 加载；42 词全音色命中，6 词部分命中，总 166/175 音色；负样本 0 |
| `official_ppn_2026-12-18`（树莓派 20 词） | 4.0.3 | Linux aarch64 · cortex-a53-aarch64 | 配 4.0.3 aarch64 绕过库 | ✅ 20/20 全 4/4；负样本 0 |
| `MOSS_all` aarch64 | 2.2.1 | Linux aarch64 | 与 bypass 包同一文件（sha256 相同） | ✅ 同 a53 实测 |
| `MOSS_all` 32 位 ARM（arm11 / a53 / a7 / a72） | 2.2.x | 32 位 ARM | ❌ 只有过期补丁 | ❌ 激活仍被拒；且需 GLIBC_2.28，LX06 只有 2.25 |
| `zh_wakewords` v4 | 4.0.3 | Windows x64 | 需配合 4.0.3 绕过库 | ✅ 可用（已实测「你好豆包」） |
| `porcupine_3.0.5_windows_bypass` | pvporcupine 3.0.5 | Windows x64 | 激活绕过（6 字节） | ✅ 新增：小华佗 4/4、你好北北 4/4、助手 3/4；内置 16 英文词 4/4 |
| `porcupine_3.0.5_raspberry-pi-aarch64_bypass` | pvporcupine 3.0.5 | Linux aarch64 · cortex-a53-aarch64 | 激活绕过（4 字节） | ✅ 新增（206 实机）：派蒙 4/4、魔镜 4/4、蛋卷 2/4、可莉可莉 1/4（0.7 灵敏度 4/4） |
| `zh_wakewords` v3 | pvporcupine 3.0.5 | Windows / 树莓派 aarch64 | 需配合上面两个 3.0.5 补丁库 | ✅ 可用；linux x86_64 的 `派蒙派蒙` 未做补丁/未测 |
| `zh_wakewords` v2.2 | 2.2.1 | Windows | 配 2.2.1 绕过库 | ✅ 可用（已实测「小七」xiaoqi） |
| `legacy/porcupine_2.2.x_raspberry-pi_patched` | 2.2.x | 树莓派 | 仅过期（4 字节 `beq→b`） | ❌ 被服务端激活拒绝 |
| `legacy/porcupine_2.2.x_windows_patched` | 2.2.x | Windows | 仅过期（6 字节 `je→jmp`） | ❌ 同上，已被 activation_bypass 取代 |

## 2. 真实语音命中记录

### 2.1 Windows（`wakeword_windows`）

| 预设 | 引擎 | 测试 wav | 结果 |
|---|---|---|---|
| xiaoqi（小七） | 2.2.1 (ver 2.2.0) | `tts_wakewords/xiaoqi.wav` | `[HIT] frame=26 t=0.83s` |
| heygoogle | 2.2.1 | `tts_wakewords/heygoogle2.wav` | `[HIT] frame=27 t=0.86s` |
| doubao（你好豆包） | 4.0.3 (ver 4.0.0) | `tts_wakewords/doubao.wav` | `[HIT] frame=42 t=1.34s` |
| porcupine | 2.2.1 | `tts_wakewords/porcupine.wav` | `[HIT] frame=30 t=0.96s` |
| xiaoqi（反例） | 2.2.1 | `tts_wakewords/porcupine.wav` | 0 命中，RC=2 |
| 麦克风 | 2.2.1 | 默认输入设备 `--seconds 2` | 正常开流/读帧/退出，RC=0 |

### 2.2 aarch64 206（MOSS / hi-moss）

- `CREATE_OK sample_rate=16000 frame_length=512 version=2.2.0`；原版 `.so` 对照返回 `PorcupineActivationRefusedError`。
- 5 种英文 TTS 音色读 “Hi Moss” 全部命中：en-US-AriaNeural 1.02s、en-US-GuyNeural 1.06s、en-US-JennyNeural 0.99s、en-US-ChristopherNeural 0.99s、en-GB-SoniaNeural 0.96s。
- 负样本：4.97s 普通英文句子 → `hits=[]`；1 秒静音 → `hits=[]`。
- 静音帧 `process([0]*512)` = `-1`；`delete()` OK。

### 2.3 2026-12-18 全量逐词复测（详见 [wakeword-test-report.md](wakeword-test-report.md)）

- Windows：9 个 `.ppn`（小七 4/4、andrew 3/4、hey google 4/4、你好北北 4/4、助手 3/4、小华佗 4/4、你好豆包 4/4、再见吧 4/4、早中晚 4/4）+ 3 个引擎各 16 个内置英文词（全 4/4），负样本 0 误触，中文词交叉互听 0 误触。
- 206 aarch64：Hi Moss 4/4；派蒙 4/4、魔镜 4/4、蛋卷 2/4、可莉可莉 1/4（0.7 灵敏度 4/4），负样本 0 误触。
- 未测：`派蒙派蒙_zh_linux_v3_0_0.ppn`（linux x86_64 平台，无对应机器/补丁库）。

### 2.4 官方 v4 多语言合集（2026-12-18，详见 [official-ppn.md](official-ppn.md)）

- **Windows（本机 4.0.3 引擎）**：48 个官方 v4 词（en 16 / zh 4 / de 5 / es 4 / fr 5 / it 4 / ja 3 / ko 3 / pt 4）全部加载成功（48/48）；
  用 edge-tts 按 9 种语言各 2–4 音色合成样本（共 175 条）测：**42 词全音色命中**，总命中 166/175（94.9%），负样本 0 误触，首次命中 1.09–1.75s（含 300ms 前导静音）。
  - 中文 4 词（你好 / 咖啡 / 水饺 / 豪猪）与英文 16 词全部 4/4。
  - 6 个部分命中词（灵敏度 0.5）：`de/himbeere 3/4`（缺 Jonas）、`fr/mon chouchou 3/4`（缺 Sylvie）、`ja/りんご 1/2`（仅 Nanami）、`ko/코뿔소 2/3`（缺 InJoon）、`pt/abacaxi 2/4`（pt-BR 两名）、`pt/fenômeno 1/4`（仅 Antonio）。
  - 灵敏度 0.7 复测：仅 `pt/fenômeno` 由 1/4 → 2/4（+ Francisca），其余 5 个不变；负样本仍 0。
- **206 aarch64 a53（4.0.3 + 新补丁 `.so`）**：树莓派 20 词（en 16 + zh 4）全部 `4/4`、负样本 0 误触、首次命中 1.14–1.49s。
- 没测：意大利语 2 音色、日语 2、韩语 3（该语言 edge-tts 可选音色本就少）；没有做多语言之间的交叉互听；a72/a76 未测。

## 3. 已知限制

1. **只测了合成语音**（TTS 念出唤醒词），真人麦克风在距离/噪声下的灵敏度、误唤醒率未系统测试。
2. **跨平台 `.ppn` 不可混用**：Windows 库解不开树莓派 `.ppn`，反之亦然（`incorrect format or belongs to a different platform`）。
3. **版本不可混用**：4.0.3 不认 v2.2.0 的 `.ppn`（`File is '2.2.0' while library is '4.0.0'`）；v3 词需 3.0.5（2026-12-18 已补：Windows x64 与 aarch64 a53 两个 3.0.5 补丁库）。
4. **2.2.x create 时的 stderr 噪音**：会打印 `[ERROR] This version of Picovoice software is no longer supported. Please upgrade to continue using.`，这是激活失败日志，但补丁已忽略返回值，不影响创建成功。
5. **32 位 ARM 暂未做激活绕过**：arm11 / cortex-a53 / cortex-a7 / cortex-a72 四个库仅含过期补丁；且这些旧库依赖 `GLIBC_2.28`（`mkdir@GLIBC_2.28`），LX06（glibc 2.25）无法加载。
6. **`MOSS_all` 里的旧 AccessKey 已被停用**；补丁版对 key 的要求只剩格式合法（32 字节 base64）。
7. `pi_activation_draft/` 里的草稿库未收录（已被 `porcupine_2.2.x_activation_bypass` 取代）。
8. **4.0.3 aarch64 补丁只做了 `cortex-a53-aarch64`**（树莓派 3B/3B+/Zero 2 W / 206）；`cortex-a72`（`8736d6be…`）与 `cortex-a76`（`36bed63a…`）是不同二进制，未做、未测。4.0.3 的 Windows 版与 a53 版需要 `requests` 模块存在（或占位模块）。
9. **官方 6 个部分命中词**看起来是音色/方言差异（pt-PT 打不中 pt-BR 训练的 `abacaxi` / `fenômeno` 等），不是模型故障；需要目标场景时请用真人录音复测。
10. 官方合集里的「小爱同学 / 天猫精灵 / 你好小智」并不存在，需要自己在 Picovoice Console 训练。

## 4. 复现命令

```bash
# 树莓派 / aarch64：冒烟
python3 packages/porcupine_2.2.x_activation_bypass/test_smoke.py \
        packages/MOSS_all/hi-moss_en_raspberry-pi_v2_2_0.ppn

# 任意平台：用自带绿色引擎测 wav 是否命中（不依赖 pip 安装 pvporcupine）
python tools/test_wav.py --engine packages/wakeword_windows/engines/2.2.1 \
       --ppn packages/wakeword_windows/ppn/xiaoqi_zh_windows_v2_2_0.ppn \
       --model packages/wakeword_windows/ppn/porcupine_params_zh_v2_2.pv \
       --wav packages/wakeword_windows/tts_wakewords/xiaoqi.wav     # → hits=[(0.83, 0)]
python tools/test_wav.py --engine packages/wakeword_windows/engines/4.0.3 \
       --ppn packages/wakeword_windows/ppn/nihaodoubao_zh_windows_v4_0_0.ppn \
       --model packages/wakeword_windows/ppn/porcupine_params_zh_v4.pv \
       --wav packages/wakeword_windows/tts_wakewords/doubao.wav     # → hits=[(1.34, 0)]

# 官方 v4 合集：Windows 48 词加载 + 15 条自带 wav（约 2.5 分钟）
cd packages/official_ppn_2026-12-18
python test_ppn.py
python test_ppn.py --wav

# 树莓派 / aarch64：4.0.3 冒烟（先 pip3 install pvporcupine==4.0.3 + sh apply_pi403.sh）
python3 packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass/test_smoke.py \
        packages/official_ppn_2026-12-18/raspberry-pi/zh/你好_raspberry-pi.ppn \
        packages/official_ppn_2026-12-18/params/porcupine_params_zh.pv

# Windows 绿色版（不依赖已安装的 pvporcupine）
cd packages/wakeword_windows
python wakeword_win.py xiaoqi --wav tts_wakewords/xiaoqi.wav
python wakeword_win.py doubao --wav tts_wakewords/doubao.wav
```
