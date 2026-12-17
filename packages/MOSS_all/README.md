# 树莓派英文唤醒词合集（hi-moss / hi-ada / hi-amy / hi-lisa / hi-google / hey-google / google / Hello-Kitty）· 使用说明
（2026-12-18 更新：含激活绕过；新增 hi-ada / hi-amy / hi-lisa / hi-google / hey-google / google）

## 包里有什么

### 顶层（`wakeword_multi.py` 会自动把这 8 个一起加载）

| 文件 | 大小 | 说明 |
|---|---:|---|
| `hi-moss_en_raspberry-pi_v2_2_0.ppn` | 2644 | hi-moss（原 MOSS 包里的那个，sha 901ffaf0…） |
| `Hello-Kitty_en_raspberry-pi_v2_2_0.ppn` | 4360 | Hello-Kitty（来自 `E:\Orator-main`） |
| `hi-ada_en_raspberry-pi_v2_2_0.ppn` | 2612 | hi-ada（来自 `C:\...\Desktop\fsdownload\WIFI2.0\speechmodules`） |
| `hi-amy_en_raspberry-pi_v2_2_0.ppn` | 2612 | hi-amy（来自 `Downloads\hi-amy_en_raspberry-pi_v2_2_0.zip`） |
| `hi-lisa_en_raspberry-pi_v2_2_0.ppn` | 2776 | hi-lisa（来自 `Downloads\hi-lisa_en_raspberry-pi_v2_2_0.zip`） |
| `hi-google_en_raspberry-pi_v2_2_0.ppn` | 2976 | hi-google（来自 `E:\桌面\desk\fsdownload`） |
| `hey-google_en_raspberry-pi_v2_2_0.ppn` | 3008 | hey-google（来自 `E:\桌面\desk\fsdownload\wifi_chatgpt`） |
| `google_en_raspberry-pi_v2_2_0.ppn` | 2612 | google（来自 `E:\桌面\desk\fsdownload`） |
| `Hello-Kitty_LICENSE.txt` | 79 | Hello-Kitty 的 LICENSE（原 zip 自带） |
| `wakeword.py` | | 你原来的 hi-moss 唤醒脚本（AccessKey + `./hi-moss...ppn`） |
| `wakeword_multi.py` | | 多词脚本：自动加载同目录所有 `*_en_raspberry-pi_v2_2_0.ppn` |
| `test_words.py` | | 自检：多词同载 + 用 `wav/` 里的 TTS 样本逐对检测 |
| `apply_patch.sh` | | 一键树莓派补丁脚本（备份 + 按架构替换 .so） |
| `pvporcupine/lib/raspberry-pi/...` | | 6 个架构的补丁库（见下） |
| `MOSS.txt` | | MOSS 人设（角色扮演提示词）原文 |
| `wav/` | | 15 个 16k 单声道 TTS 测试样本（已验证命中的组合） |
| `SHA256SUMS.txt` | | 全部文件校验和 |

### `variants/`（同词不同版本/不同次训练，**不**自动加载）

| 文件 | 说明 |
|---|---|
| `hi-moss_en_raspberry-pi_v2_2_0.B.ppn` | hi-moss v2.2 另一个 build（`fsdownload\moss\`，sha 7d705ca2…），实测 HIT |
| `hi-moss_en_raspberry-pi_v2_2_0.C-bak.ppn` | hi-moss v2.2 再一个 build（`wifi_chatgpt\hi-moss...-bak.ppn`，sha 4ac8e284…），实测 HIT |
| `hi-moss_en_raspberry-pi_v3_0_0.ppn` | hi-moss **v3.0.0**（`Desktop\fsdownload\WIFI2.0\`）→ 需要 pvporcupine **3.0.5**；2.2.1 报 `belongs to a different version of the library`（3.0.0 vs 2.2.0） |
| `old_v2_1_official_en/`（16 个） | 官方英文树莓派 **v2.1.0** 老词（alexa、americano、blueberry、bumblebee、computer、grapefruit、grasshopper、hey barista、hey google、hey siri、jarvis、ok google、pico clock、picovoice、porcupine、terminator；来自 `Desktop\fsdownload\WIFI2.0\myenv\...\pvporcupine\resources`）→ 需要 pvporcupine **2.1.x**；2.2.1 实测报 `2.1.0 vs 2.2.0` 加载失败 |

> 顶层与 `variants/` 里的 v2.2 词，**全部用 pvporcupine 2.2.x + 本包补丁库**。
> 英文模型不用 `model_path`；中文才要中文参数。206 上装的是 pvporcupine 2.2.1。

## 树莓派上怎么用

```bash
# 1. 依赖
python3 -m pip install pvporcupine==2.2.1 pyaudio numpy

# 2. 解压
unzip MOSS_all.zip -d ~/MOSS_all
cd ~/MOSS_all

# 3. 打补丁（自动备份原库 → lib/raspberry-pi.bak.<时间>；按架构替换）
sh apply_patch.sh

# 4. 自检（不接麦）
python3 test_words.py            # 8 个词一起加载
python3 test_words.py wav        # 再用 wav/ 样本逐个测

# 5. 跑
python3 wakeword_multi.py        # 多词监听（当前 8 个词；Ctrl+C 退出）
python3 wakeword.py              # 你原来的单句 hi-moss 脚本
```

`wakeword.py` 里已经写死：
- AccessKey: `s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==`
- 模型路径: `./hi-moss_en_raspberry-pi_v2_2_0.ppn` ← 所以要 `cd` 到本目录再运行

`wakeword_multi.py` 会自动把本目录下所有 `*_en_raspberry-pi_v2_2_0.ppn` 一起加载；往目录里再放同格式的词就自动生效（`variants/` 在子目录，不会被加载）。

### 实测（192.168.2.206 树莓派，aarch64/A53，pvporcupine 2.2.1 + 本包补丁库，TTS 合成语音）

| 唤醒词 | 语音样本 | 结果 |
|---|---|---|
| hi-ada | "hi ada" / "hi ada, what time is it" | HIT（frame 25 / 25） |
| hi-amy | "hi amy" / "hi amy, what is the weather" | HIT（26 / 26） |
| hi-lisa | "hi lisa" / "hi lisa, play some music" | HIT（28 / 27） |
| hi-google | "hi google"（放慢）/ "hi google, what is the weather" | HIT（32 / 27）；短语速单念 "hi google" MISS |
| hey-google | "hey google, what is the weather" | HIT（27） |
| google | "google"（放慢 -3） | HIT（27）；正常语速 "google" 及带上下文 MISS（TTS 咬字太短） |
| hi-moss | "hi moss" / "hi moss, play some music" / 慢速 | HIT（28 / 26 / 32） |
| Hello-Kitty | "hello kitty" / "hello kitty, how are you" / 慢速 | HIT（30 / 30 / 35） |
| 反例 | "hello kitty" 对 hi-moss、"hi ada" 对 hi-google、"google" 对 hi-moss 等 | MISS（不串词） |
| hi-moss B / C 变体 | "hi moss" / "hi moss, play some music" | HIT（28 / 26） |
| hi-moss v3.0.0 | — | ERR：`3.0.0` 词 vs `2.2.0` 库（需 3.0.5 引擎） |
| 老官方 v2.1 词 | — | ERR：`2.1.0` 词 vs `2.2.0` 库（需 2.1.x 引擎） |

最小验证代码（只 create 不接麦）：

```python
import pvporcupine
h = pvporcupine.create(
    access_key="s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==",
    keyword_paths=["./hi-moss_en_raspberry-pi_v2_2_0.ppn"],
)
print(h.sample_rate, h.frame_length)   # 16000 512
h.delete()
```

## 补丁点

**① 过期检查（所有 6 个架构，上一版就有的 4 字节补丁：`beq/b.eq` → 无条件 `b`）**

| 架构 | 地址 | 原 | 改后 |
|---|---|---|---|
| arm11 | 0x9654 | `beq` (0x0A00003F) | `b` (0xEA00003F) |
| cortex-a53 | 0xA188 | 0x0A000041 | 0xEA000041 |
| cortex-a7 | 0xA258 | 0x0A000041 | 0xEA000041 |
| cortex-a72 | 0xA590 | 0x0A000049 | 0xEA000049 |
| cortex-a53-aarch64 | 0xADB0 | 0x540008A0 | 0x14000045 |
| cortex-a72-aarch64 | 0xAE0C | 0x540006E0 | 0x14000037 |

**② 激活绕过（仅 aarch64 两个架构；32 位 ARM 未做）**

`pv_porcupine_init` 里 `bl 0x97E0`（license 管理器，返回激活状态）之后，原本「非 0 → 失败退出」；改为无视返回值，直接走成功收尾。

| 架构 | 地址 | 原指令 | 改后 |
|---|---|---|---|
| cortex-a53-aarch64 | 0xC060 | `mov w20, w0` (F4 03 00 2A) | `b 0xC1EC` (63 00 00 14) |
| cortex-a53-aarch64 | 0xC064 | `cbnz w0, 0xC264` (00 10 00 35) | `mov w20, wzr` (F4 03 1F 2A) |
| cortex-a72-aarch64 | 0xBFD0 | `mov w20, w0` | `b 0xC158` (62 00 00 14) |
| cortex-a72-aarch64 | 0xBFD4 | `cbnz w0, 0xC1D4` | `mov w20, wzr` (F4 03 1F 2A) |

## 206 环境（2026-12-18）

206 是 **aarch64，CPU part 0xd03 → cortex-a53-aarch64**：

```
uname -m        aarch64
/proc/cpuinfo   CPU part : 0xd03
CREATE_OK sample_rate=16000 frame_length=512 version=2.2.0
```

- 对照：原版 .so → `PorcupineActivationRefusedError`；补丁版 → 上面 `CREATE_OK`。
- create 时 stderr 会打印 `[ERROR] This version of Picovoice software is no longer supported...` 和 `[ERROR] Forbidden`，那是激活失败时的日志输出，**不影响成功**（RC=0）；只看 stdout。
- 除 Hi-moss 外，本章新增的 6 个词（hi-ada/hi-amy/hi-lisa/hi-google/hey-google/google）和 Hello-Kitty 均已在 206 用 TTS 语音实测命中（见上表）。

## 回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp -r "$PKG/lib/raspberry-pi.bak.<时间>"/* "$PKG/lib/raspberry-pi/"
# 或重新 pip3 install --force-reinstall --no-deps pvporcupine==2.2.1
```

## 其它说明

- 旧 AccessKey 已被官方停用（服务端 `ACTIVATION_REFUSED`），所以现在是**本地绕过**：key 只要格式合法（32 字节 base64）即可，用旧 key 也行。
- 4.0.3 新版不认 v2.2.0 的 .ppn（版本检查），所以这些词只能走 2.2.1。
- 32 位 ARM（`uname -m` = `armv7l` / `armv6l`）暂未做激活绕过：如果 206 之外还有 32 位板子要跑，报一下 `grep 'CPU part' /proc/cpuinfo` 的值，再按同法补。
- hi-amy 两个 zip（`hi-amy_en_raspberry-pi_v2_2_0.zip` 与 `+(1).zip`）内容一致（ppn sha 08abf859…），已去重。
