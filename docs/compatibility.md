# 实测记录与兼容性总表

所有结果均为 2026-12-18 实测。测试环境：

- **测试机 A**：Windows 本机，Python 3.13，绿色引擎 2.2.1 / 3.0.5 / 4.0.3（另有系统 pvporcupine 2.2.1 / 4.0.3）
- **测试机 B**：`192.168.2.206`（Armbian，aarch64，CPU part `0xd03` → cortex-a53-aarch64，glibc 2.35，Python 3.10），pvporcupine 2.1.0 / 2.2.1 / 3.0.5 / 4.0.3
- **对照设备**：LX06 小爱音箱 Pro（armv7l 32 位，glibc 2.25）→ 目前跑不了 2.2.x 补丁库

## 1. 总表

| 包 | SDK | 平台 / 架构 | 补丁内容 | 结论 |
|---|---|---|---|---|
| `wakeword_windows` | 2.2.1 | Windows x64 | 过期 + 激活绕过 | ✅ 真实语音命中（小七 / hey google / hi lucy / andrew / porcupine；见 §2.5） |
| `wakeword_windows` | 4.0.3 | Windows x64 | 激活绕过 | ✅ 真实语音命中（你好豆包 + 官方 你好/咖啡/水饺/豪猪 v4，全 4/4；见 §2.5） |
| `wakeword_windows` | 3.0.5 | Windows x64 | 激活绕过 | ✅ 真实语音命中（小华佗 / 你好北北 / 助手 + 内置 16 英文词 4/4） |
| `wakeword_windows` 新包（2026-12-18 zip） | 2.2.1 + 4.0.3 | Windows x64 | 补丁 DLL，但 zip 原版脚本缺 `requests` 占位 | ⚠️ 8 个 `.ppn` + 两引擎各 16 内置词 40 用例全 4/4；⚠️ 原版脚本 4.0.3 预设 `ModuleNotFoundError`，**仓库版已修**（§2.5） |
| `porcupine_2.2.x_activation_bypass` | 2.2.1 | Linux aarch64 `cortex-a53-aarch64` | 过期 + 激活绕过 | ✅ 206 真机：Hi Moss 5 种音色全命中；MOSS 新包 8 词 + B/C 全 4/4 |
| `porcupine_2.2.x_activation_bypass` | 2.2.1 | Linux aarch64 `cortex-a72-aarch64` | 过期 + 激活绕过 | ⚠️ 仅静态核对，未上真机 |
| `porcupine_2.2.x_activation_bypass` | 2.2.1 | Windows x64（2.2.1 DLL） | 过期 + 激活绕过 | ✅ create / process(静音) / delete 通过；真实语音见 `wakeword_windows` |
| `porcupine_4.0.3_windows_bypass` | 4.0.3 | Windows x64 | 激活绕过（6 字节） | ✅ create / process 20 帧 / delete 通过；官方 48 词加载 48/48、42 词全音色命中 |
| `porcupine_4.0.3_raspberry-pi-aarch64_bypass` | 4.0.3 | Linux aarch64 · cortex-a53-aarch64 | 激活绕过（新增，4 字节） | ✅ 新增（206 实机）：官方 v4 树莓派 20 词（en 16 + zh 4）全部 4/4、负样本 0 |
| `porcupine_2.1.0_raspberry-pi-aarch64_bypass` | **2.1.0** | Linux aarch64 · cortex-a53-aarch64 | 激活绕过（新增，4 字节 `0x4CFC`） | ✅ 新增（206 实机）：MOSS `old_v2_1_official_en` 16 词全部 4/4、负样本 0（§2.6） |
| `official_ppn_2026-12-18`（Windows 48 词） | 4.0.3 | Windows x64 | 配 4.0.3 Windows 绕过库 | ✅ 48/48 加载；42 词全音色命中，6 词部分命中，总 166/175 音色；负样本 0 |
| `official_ppn_2026-12-18`（树莓派 20 词） | 4.0.3 | Linux aarch64 · cortex-a53-aarch64 | 配 4.0.3 aarch64 绕过库 | ✅ 20/20 全 4/4；负样本 0 |
| `MOSS_all` aarch64 | 2.2.1 | Linux aarch64 | 与 bypass 包同一文件（sha256 相同） | ✅ 同 a53 实测；新包顶层 8 词 + hi-moss B/C 共 10 词全 4/4（§2.6） |
| `MOSS_all` variants v3.0.0 | 3.0.5 | Linux aarch64 · cortex-a53-aarch64 | 3.0.5 补丁库 | ✅ hi-moss v3.0.0 4/4（ver 3.0.0） |
| `MOSS_all` variants old v2.1（16 词） | 2.1.0 | Linux aarch64 · cortex-a53-aarch64 | 2.1.0 补丁库（新增） | ✅ 16/16 全 4/4；2.2.1 下 16/16 加载失败（`2.1.0 vs 2.2.0`） |
| `MOSS_all` 32 位 ARM（arm11 / a53 / a7 / a72） | 2.2.x | 32 位 ARM | ❌ 只有过期补丁 | ❌ 激活仍被拒；且需 GLIBC_2.28，LX06 只有 2.25 |
| `zh_wakewords` v4 | 4.0.3 | Windows x64 | 需配合 4.0.3 绕过库 | ✅ 可用（已实测「你好豆包」） |
| `porcupine_3.0.5_windows_bypass` | pvporcupine 3.0.5 | Windows x64 | 激活绕过（6 字节） | ✅ 新增：小华佗 4/4、你好北北 4/4、助手 3/4；内置 16 英文词 4/4 |
| `porcupine_3.0.5_raspberry-pi-aarch64_bypass` | pvporcupine 3.0.5 | Linux aarch64 · cortex-a53-aarch64 | 激活绕过（4 字节） | ✅ 新增（206 实机）：派蒙 4/4、魔镜 4/4、蛋卷 2/4、可莉可莉 1/4（0.7 灵敏度 4/4） |
| `zh_wakewords` v3 | pvporcupine 3.0.5 | Windows / 树莓派 aarch64 | 需配合上面两个 3.0.5 补丁库 | ✅ 可用；linux x86_64 的 `派蒙派蒙` 已实测（3.0.5 Linux 补丁 + `zh_v3.0`）：单念 5/7、句内 2/3、负例 0/15 |
| `zh_wakewords` v2.2 | 2.2.1 | Windows | 配 2.2.1 绕过库 | ✅ 可用（已实测「小七」xiaoqi） |
| `legacy/porcupine_2.2.x_raspberry-pi_patched` | 2.2.x | 树莓派 | 仅过期（4 字节 `beq→b`） | ❌ 被服务端激活拒绝 |
| `legacy/porcupine_2.2.x_windows_patched` | 2.2.x | Windows | 仅过期（6 字节 `je→jmp`） | ❌ 同上，已被 activation_bypass 取代 |
| `porcupine_linux_x86_64_bypass`（新增，2026-12-18） | 2.2.1 / 3.0.5 / 4.0.3 | Linux x86_64 | 激活绕过（6 字节 / 版本） | ✅ jd81（Debian 13 x86_64）：2.2.1 `INIT_OK 2.2.0`、3.0.5 `INIT_OK 3.0.0`、4.0.3 `INIT_OK 4.0.0`；Hey GLaDOS / 派蒙派蒙 / 官方中文 v4 四词均命中 |
| `porcupine_android_bypass`（新增，2026-12-18） | 2.2.1 / 4.0.2 | Android `armeabi-v7a` / `arm64-v8a` | 激活绕过（1 字节 / 3 字节） | ✅ 两台 MI 5s Plus（Android 8.0 / 9）：4 个官方中文 Android v4 词（你好 / 咖啡 / 水饺 / 豪猪）加载 + TTS 命中；512 词扫描仅这 4 个可用；第三方 10 词 10/10 平台不符。详见 [ppn-android.md](ppn-android.md) |
| 第三方 10 个 `.ppn`（Windows / Android / Linux x86_64 / Linux aarch64） | 2.2.1 / 3.0.5 | 多平台 | 配合对应平台补丁库 | ✅ 10 个中 9 个至少一个平台可用（Windows 3 + Linux x86_64 1 + Linux aarch64 5，其中 keyword 两文件相同）；仅 macOS v3.0.0 那个未测。详见 [ppn-thirdparty-10-linux.md](ppn-thirdparty-10-linux.md) |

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

### 2.5 新包复测 `wakeword_windows.zip`（2026-12-18，详见 [moss-ww-report.md](moss-ww-report.md)）

- **8 个 `.ppn`**（xiaoqi、hey google、hi lucy、你好豆包、官方 你好/咖啡/水饺/豪猪）全部 **4/4** 命中（1.06–1.66s），负样本 0/8。
- **2.2.1 / 4.0.3 两引擎各 16 个内置英文词**：全部 **4/4**（1.15–1.60s），合计 40 用例全过、负样本 0。
- 中文 6 词交叉互听（xiaoqi / doubao / nihao / kafei / shuijiao / haozhu）**0 误触**；`heygoogle ↔ hilucy` 0。
- ⚠️ **zip 原版 `wakeword_win.py` 漏了 4.0.x 的 `requests` 占位模块**：无 `requests` 的机器上 5 个 4.0.3 预设直接 `ModuleNotFoundError`（2.2.1 预设不受影响）。**仓库版已修**，15 个预设逐个 `--wav` 验证全 `[HIT]`（RC=0），4 个反例 RC=2。

### 2.6 新包复测 `MOSS_all.zip`（2026-12-18，206 aarch64 a53，详见 [moss-ww-report.md](moss-ww-report.md)）

- **顶层 8 词**（hi-moss / Hello-Kitty / hi-ada / hi-amy / hi-lisa / hi-google / hey-google / google）+ **hi-moss B/C 两个 build**：10/10 全 **4/4**（1.12–1.50s），负样本 0/8；包内 `test_words.py wav` → `hit=15 miss=0`。
- **hi-moss v3.0.0**（`variants/`）：配 pvporcupine 3.0.5 + 3.0.5 aarch64 补丁库 **4/4**（ver 3.0.0，1.31–1.38s）；2.2.1 下报 `3.0.0 vs 2.2.0`。
- **`variants/old_v2_1_official_en/` 16 个旧 v2.1 官方词**：2.2.1 下 16/16 加载失败（`keyword file is '2.1.0' while the library is '2.2.0'`）；用**新做的 pvporcupine 2.1.0 补丁**（[porcupine-2.1.0-bypass.md](porcupine-2.1.0-bypass.md)，4 字节 `0x4CFC`）后 **16/16 全 4/4**（1.15–1.60s），负样本 0/32×16。
- ⚠️ **交叉互触**：`google` / `hey-google` / `hi-google` 三词互相触发（都含 "google"）：`google` 检测器被另外两个词各触发 4 条（共 8 条），`hey-google ↔ hi-google` 互触各 4 条；其余 5 词两两 0 误触。**建议三词只启用一个。**

### 2.7 pvporcupine 2.1.0 树莓派 aarch64 补丁（新增）

- 文件 `lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so`（249,848 B），只改 1 处 4 字节：偏移 `0x4CFC` `f3 03 00 2a`（`mov w19, w0`）→ `f3 03 1f 2a`（`mov w19, wzr`），位于 `pv_porcupine_init@0x4740` 内 `bl 0xe5d0`（激活检查）之后。
- 原版 sha256 `bd56af3b…` → 补丁 `7724adcc…`；原版 create 抛 `PorcupineInvalidArgumentError`（stderr `[ERROR] Forbidden`），补丁后 `CREATE_OK ... version=2.1.0`。
- `apply_pi210.sh` 四路径（幂等跳过 / 备份+替换 / sha 变化 / 版本不匹配守卫拒绝）实测通过；2.1.0 仅 a53 aarch64，a72/a76 与 Windows 2.1.0 未做。

### 2.8 第三方 10 个 `.ppn` 全平台补测 + Linux x86_64/aarch64（2026-12-18，详见 [ppn-thirdparty-10-linux.md](ppn-thirdparty-10-linux.md)）

- **Linux x86_64 新补丁**：2.2.1 `0xb5bf` / 3.0.5 `0xf3df` / 4.0.3 `0x1824c` 各改 6 字节，jd81 真机全部 `INIT_OK`（2.2.0 / 3.0.0 / 4.0.0）。
- **jd81 x86_64**：`hey-glad-os_en_linux_v2_2_0.ppn` 正例单词 4/5、句内 4/6，但 `Hey Gladis/Gladys/Glad OS` 全部误触（3/3）；`派蒙派蒙_zh_linux_v3_0_0.ppn`（3.0.5 + `zh_v3.0`）单念 5/7、句内 2/3、负例 0/15；官方中文 Linux v4 四词（4.0.3 + `zh_v4.0`，70 条 TTS）：你好 7/7、咖啡 6/7、水饺 7/7、豪猪 7/7，句内 5/6、4/6、6/6、6/6，四词交叉 0 误触。
- **jd73 aarch64（Neoverse-N1，CPU part `0xd0c`，需把 `_util.py` 的 CPU part 判断回退到 cortex-a53-aarch64 后加载树莓派补丁库）**：
  - `keyword.ppn` / `keyword_linux.ppn`（字节相同，树莓派 aarch64 v2.2.0，韩文「도깨비야」）：2.2.1 + `ko_v2.2` 加载成功，单念 3/3、句内 9/9、负例 0/8；`깨비야` 单独也触发 3/3。
  - `hey-pipi.ppn`（树莓派 aarch64 v3.0.0）与 `hey-pee-dar.ppn`、`EduPin.ppn`：2.2.1 报 `3.0.0 vs 2.2.0`；**3.0.5 aarch64 补丁加载成功**。`Hey PiPi` 5/5 / 句内 4/4，但 Hey Pippi/Pippy/Peepy/P. D./Peedee 全误触（2/2）；`Hey Pee Dar` 5/5、句内 4/4、负例 0/16；`EduPin` 5/5、`Hey EduPin` 5/5、韩文拼读 2/2，近音 `EduPing`/`Eh doo pin` 2/2 误触。
  - 对照：`hey-glad` 在 aarch64 3.0.5 报平台不符；`hey-pipi/peedar/EduPin` 在 x86_64 3.0.5 也报平台不符。
- **矩阵**：Windows 3（Wakeup、Hey-Loki、keyword_windows）+ Linux x86_64 1（hey-glad）+ Linux aarch64 5（keyword、keyword_linux、hey-pipi、hey-pee-dar、EduPin）= **9/10 可用**；仅 `Hello-My-Car_en_mac_v3_0_0.ppn`（macOS v3.0.0）未测。

### 2.9 Android 平台（2026-12-18，详见 [ppn-android.md](ppn-android.md)）

- **Android 2.2.1 `armeabi-v7a` 补丁**：`0x9ae8` `d6 d0`（`beq #0x9a98`）→ `d6 e7`（`b #0x9a98`），只改 1 字节；MI 5s Plus（`app_process32`）`ver=2.2.0 rate=16000 frame=512`、`INIT_OK`。
- **Android 4.0.2 `arm64-v8a` 补丁**：`0xdb94` `95 f8 ff 34`（`cbz w21, #0xdaa4`）→ `c4 ff ff 17`（`b #0xdaa4`），改 3 字节；`app_process64` 上 `ver=4.0.0`、`INIT_OK`、静音帧 `process=-1`。JNI `init` 为 5 参数（多 `device`，传 `""`）。
- **512 词全量扫描**（Android 4.0.2 + `zh_v4.0`，`.190` 与 `.200` 结果逐行一致）：仅 4 个可加载 = `keyword_files_zh/android/{你好,咖啡,水饺,豪猪}_android.ppn`（v4.0.0）；英文模型 0/512；39 个版本不符为 `openSleep/legacy_binary/*_android.ppn`（v1.5.0），其余 469 平台不符；合集里没有 Android v2.x / v3.x 词。
- **四词 TTS**（`.190`，灵敏度 0.5，每词 70 条）：你好 7/7、咖啡 6/7、水饺 7/7、豪猪 7/7；句内 5/6、4/6、6/6、6/6；四词交叉 0/39；误触只见同音/近音（尼好、咖啡厅、卡飞、水脚、睡觉、毫猪、豪竹），与 Linux x86_64 4.0.3 逐项一致。
- **第三方 10 个 `.ppn`**：Android 2.2.1（armv7）与 Android 4.0.2（arm64）均 10/10 平台不符。

## 3. 已知限制

1. **只测了合成语音**（TTS 念出唤醒词），真人麦克风在距离/噪声下的灵敏度、误唤醒率未系统测试。
2. **跨平台 `.ppn` 不可混用**：Windows 库解不开树莓派 `.ppn`，反之亦然（`incorrect format or belongs to a different platform`）。
3. **版本不可混用**：4.0.3 不认 v2.2.0 的 `.ppn`（`File is '2.2.0' while library is '4.0.0'`）；v3 词需 3.0.5（2026-12-18 已补：Windows x64 与 aarch64 a53 两个 3.0.5 补丁库）；v2.1.0 旧词需 2.1.0（2026-12-18 已补 aarch64 a53 补丁库）。
4. **2.2.x create 时的 stderr 噪音**：会打印 `[ERROR] This version of Picovoice software is no longer supported. Please upgrade to continue using.`，这是激活失败日志，但补丁已忽略返回值，不影响创建成功。
5. **32 位 ARM 暂未做激活绕过**：arm11 / cortex-a53 / cortex-a7 / cortex-a72 四个库仅含过期补丁；且这些旧库依赖 `GLIBC_2.28`（`mkdir@GLIBC_2.28`），LX06（glibc 2.25）无法加载。
6. **`MOSS_all` 里的旧 AccessKey 已被停用**；补丁版对 key 的要求只剩格式合法（32 字节 base64）。
7. `pi_activation_draft/` 里的草稿库未收录（已被 `porcupine_2.2.x_activation_bypass` 取代）。
8. **4.0.3 aarch64 补丁只做了 `cortex-a53-aarch64`**（树莓派 3B/3B+/Zero 2 W / 206）；`cortex-a72`（`8736d6be…`）与 `cortex-a76`（`36bed63a…`）是不同二进制，未做、未测。4.0.3 的 Windows 版与 a53 版需要 `requests` 模块存在（或占位模块）。
9. **官方 6 个部分命中词**看起来是音色/方言差异（pt-PT 打不中 pt-BR 训练的 `abacaxi` / `fenômeno` 等），不是模型故障；需要目标场景时请用真人录音复测。
10. 官方合集里的「小爱同学 / 天猫精灵 / 你好小智」并不存在，需要自己在 Picovoice Console 训练。
11. **google 家族三词互触**：`MOSS_all` 里 `google` / `hey-google` / `hi-google` 互相触发（词都含 google），同时启用会一次喊出多个命中，建议只留一个；官方 v2.1/v2.2/v3/v4 的 `google` 组合同理。
12. **`wakeword_windows.zip` 原版脚本**缺 4.0.x 的 `requests` 占位（没装 requests 时 4.0.3 预设崩）；仓库版 `wakeword_win.py` 已修，zip 原件保持交付原样。
13. **2.1.0 补丁只做了 cortex-a53-aarch64**（206 实测）；a72/a76 aarch64 与 Windows 2.1.0 未做。2.2.x / 3.0.5 / 4.0.3 的 32 位 ARM 库仍只有过期补丁。
14. **Linux x86_64 补丁只做了 2.2.1 / 3.0.5 / 4.0.3 三个版本**（amd64），其他版本/架构未做；4.0.3 Linux wheel 的 Python 封装需要 `requests`。
15. **通用 aarch64 机器（如 Neoverse-N1 `0xd0c`）**跑树莓派补丁库：需把 `pvporcupine/_util.py` 中 `_pv_linux_machine()` 对未知 CPU part 的 `raise NotImplementedError` 改成 `return 'cortex-a53-aarch64'`，真机/树莓派无需改。
16. **第三方词误触**：`hey-glad`（Hey Gladis/Gladys/Glad OS 全中）、`hey-pipi`（Hey Pippi/Pippy/Peepy/P. D./Peedee 全中）、`EduPin`（EduPing）、`keyword`（깨비야）区分度差或含子串误触，正式使用前请叠加上下文/二次校验。
17. **`Hello-My-Car_en_mac_v3_0_0.ppn`** 是 macOS 平台 v3.0.0，尚未做 macOS 补丁库、无 macOS 真机；可后续用 GitHub Actions `macos-*` runner 补测。
18. **Android 补丁只做了 2.2.1 `armeabi-v7a` 与 4.0.2 `arm64-v8a`**；3.0.3 AAR 已拿到但合集里没有 Android v3 词未打；4.0.2 的 `armeabi-v7a` 未打。Android 端用 `app_process32/64` + 自编译 dex（`classes.jar` 必须一起打 dex），未做成 APK；Android 端 TTS 只测 `.190`、灵敏度只测 0.5。`openSleep/legacy_binary/*_android.ppn`（v1.5.0）需 Android 1.5 老库，不追。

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
python wakeword_win.py hilucy --wav tts_wakewords/hilucy.wav

# 206：MOSS_all 自检（v2.2 八词 + 15 条随包 wav）
cd packages/MOSS_all && python3 test_words.py wav        # → hit=15 miss=0

# 206：pvporcupine 2.1.0 补丁（独立目录，不动系统 2.2.1）
pip3 install --no-deps --target /tmp/pv210 pvporcupine==2.1.0
cp packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so \
   /tmp/pv210/pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/
PYTHONPATH=/tmp/pv210 python3 packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/test_smoke.py \
   "packages/MOSS_all/variants/old_v2_1_official_en/hey google_raspberry-pi.ppn"
```
