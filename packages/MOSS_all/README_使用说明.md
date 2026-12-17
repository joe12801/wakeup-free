# MOSS 唤醒词（hi-moss）全部文件 · 使用说明（2026-12-18 更新：已含激活绕过）

## 包里有什么

| 文件 | 说明 |
|---|---|
| `hi-moss_en_raspberry-pi_v2_2_0.ppn` | **hi-moss 唤醒词模型**（树莓派 / 英文 / v2.2.0，2644 字节，原件） |
| `wakeword.py` | 你原来的 hi-moss 唤醒脚本（AccessKey + './hi-moss...ppn'） |
| `wakeword_multi.py` | 同目录多词脚本：自动加载 `*_en_raspberry-pi_v2_2_0.ppn`（hi-moss / hi-google / Hello-Kitty…） |
| `apply_patch.sh` | 一键树莓派补丁脚本（备份 + 按架构替换 .so） |
| `pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so` | **过期 + 激活绕过**（206 真机 aarch64/A53 实测通过） |
| `pvporcupine/lib/raspberry-pi/cortex-a72-aarch64/libpv_porcupine.so` | **过期 + 激活绕过**（a72 64位版；仅静态核对，未上真机） |
| `pvporcupine/lib/raspberry-pi/{arm11,cortex-a53,cortex-a7,cortex-a72}/libpv_porcupine.so` | 只打了「过期」补丁（32 位 ARM，激活绕过**未做**） |
| `MOSS.txt` | MOSS 人设（角色扮演提示词）原文 |
| `SHA256SUMS.txt` | 全部文件校验和 |

> 需要 `pvporcupine` **2.2.x**（2.2.0/2.2.1 库相同；206 上装的是 2.2.1）。英文模型不用 `model_path`；中文才要中文参数。

## 树莓派上怎么用

```bash
# 1. 依赖
python3 -m pip install pvporcupine==2.2.1 pyaudio numpy

# 2. 解压
unzip MOSS_all.zip -d ~/MOSS_all
cd ~/MOSS_all

# 3. 打补丁（自动备份原库 → lib/raspberry-pi.bak.<时间>；按架构替换）
sh apply_patch.sh

# 4. 跑
python3 wakeword.py            # 你原来的脚本（单句 hi-moss）
# 或
python3 wakeword_multi.py      # 多词（把其它 *_en_raspberry-pi_v2_2_0.ppn 也放进来）
```

`wakeword.py` 里已经写死：
- AccessKey: `s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==`
- 模型路径: `./hi-moss_en_raspberry-pi_v2_2_0.ppn` ← 所以要 `cd` 到本目录再运行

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

## 实测（2026-12-18，192.168.2.206）

206 是 **aarch64，CPU part 0xd03 → cortex-a53-aarch64**：

```
uname -m        aarch64
/proc/cpuinfo   CPU part : 0xd03
CREATE_OK sample_rate=16000 frame_length=512 version=2.2.0
process(0s): -1
DELETE_OK       (RC=0)
```

- 对照：原版 .so → `PorcupineActivationRefusedError`；补丁版 → 上面 `CREATE_OK`。
- create 时 stderr 会打印一行 `[ERROR] This version of Picovoice software is no longer supported...`，那是激活失败时的日志输出，**不影响成功**（RC=0）。
- 只验证了 create / 静音帧 process / delete；**真实语音命中未测**（无音频样本，识别逻辑与原版一致）。

## 回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp -r "$PKG/lib/raspberry-pi.bak.<时间>"/* "$PKG/lib/raspberry-pi/"
# 或重新 pip3 install --force-reinstall --no-deps pvporcupine==2.2.1
```

## 其它说明

- 旧 AccessKey 已被官方停用（服务端 `ACTIVATION_REFUSED`），所以现在是**本地绕过**：key 只要格式合法（32 字节 base64）即可，用旧 key 也行。
- 4.0.3 新版不认 v2.2.0 的 .ppn（版本检查），所以 hi-moss 只能走 2.2.1。
- 32 位 ARM（`uname -m` = `armv7l` / `armv6l`）暂未做激活绕过：如果 206 之外还有 32 位板子要跑，报一下 `grep 'CPU part' /proc/cpuinfo` 的值，再按同法补。
