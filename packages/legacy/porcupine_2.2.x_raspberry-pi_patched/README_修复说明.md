# Porcupine 唤醒词 .ppn「过期」修复说明

- 目标文件：`hi-moss_en_raspberry-pi_v2_2_0.ppn`（2644 字节，2023-05-29，Porcupine 模型 v2.2.0）
- 搭配 SDK：**pvporcupine 2.2.x**（2.2.0 / 2.2.1 的原生库完全相同）

## 一、为什么会"过期"

`.ppn` 里带了一个到期时间戳（解析后结构 +0xc）。`pv_porcupine_init` 初始化时做：

```
if (expiry == -1)  -> 永不过期，直接继续
days = (expiry - now) / 86400
if (days > 0)      -> 打印警告 "license expires in %d days" 后继续
else               -> 打印 "your license has expired." 并返回失败，初始化失败
```

所以把「== -1 才放行」的那个条件跳转改成**无条件跳转**，等价于把该 .ppn 当作永不过期。

## 二、版本必须对（关键）

| 文件名结尾 | 模型版本 | 对应 pvporcupine |
|---|---|---|
| `_v2_2_0.ppn`（你这个） | 2.2.0 | **2.2.x** |
| `_v3_0_0.ppn` | 3.0.0 | 3.0.x |
| `_v4_0_0.ppn` | 4.0.0 | 4.0.x |

先确认树莓派上装的是 2.2.x：

```bash
pip show pvporcupine
```

不是 2.2.x 就装回来：

```bash
pip install pvporcupine==2.2.1
```

## 三、补丁点（只改 4 字节，文件大小不变）

| 架构库 | 地址 | 原指令 | 改后 |
|---|---|---|---|
| arm11 | 0x9654 | `beq 0x9758` (0x0A00003F) | `b 0x9758` (0xEA00003F) |
| cortex-a53 | 0xA188 | `beq 0xA294` (0x0A000041) | `b 0xA294` (0xEA000041) |
| cortex-a7 | 0xA258 | `beq 0xA364` (0x0A000041) | `b 0xA364` (0xEA000041) |
| cortex-a72 | 0xA590 | `beq 0xA6BC` (0x0A000049) | `b 0xA6BC` (0xEA000049) |
| cortex-a53-aarch64 | 0xADB0 | `b.eq 0xAEC4` (0x540008A0) | `b 0xAEC4` (0x14000045) |
| cortex-a72-aarch64 | 0xAE0C | `b.eq 0xAEE8` (0x540006E0) | `b 0xAEE8` (0x14000037) |

补丁后已用 `llvm-objdump` 复核：6 条分支都变成无条件 `b`，目标均为正常继续路径。

## 四、部署（树莓派上）

把本目录（含 `pvporcupine/` 和 `apply_patch.sh`）整体拷到树莓派，然后：

```bash
sh apply_patch.sh
python3 wakeword.py
```

脚本会：备份原库到 `lib/raspberry-pi.bak.<时间>`，然后按架构逐个替换。

手动版：

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp -r "$PKG/lib/raspberry-pi" "$PKG/lib/raspberry-pi.bak"
cp -r pvporcupine/lib/raspberry-pi/. "$PKG/lib/raspberry-pi/"
```

## 五、验收

```bash
python3 wakeword.py
# 不再报 "your license has expired."，进入监听；说 "Hi Moss" 应打印「我听到了！」
```

## 六、回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp -r "$PKG/lib/raspberry-pi.bak"/* "$PKG/lib/raspberry-pi/"
```

## 七、文件清单（SHA256 前 16 位）

| 文件 | 大小 | SHA256 |
|---|---|---|
| lib/raspberry-pi/arm11/libpv_porcupine.so | 128832 | 0998BF10FF18F091 |
| lib/raspberry-pi/cortex-a53/libpv_porcupine.so | 132948 | FC8A9FBEFFB304AD |
| lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so | 146040 | 8BA9901074024144 |
| lib/raspberry-pi/cortex-a7/libpv_porcupine.so | 132948 | 0FB0BE5EC7310C10 |
| lib/raspberry-pi/cortex-a72/libpv_porcupine.so | 137044 | C913C1EA582E6BE9 |
| lib/raspberry-pi/cortex-a72-aarch64/libpv_porcupine.so | 146040 | 2603DB8AEDE1D946 |

## 八、未验证 / 备注

- **未在真机（树莓派）上运行验证** —— 本机是 Windows，树莓派不在手边；结构上已反汇编复核。跑一遍 `wakeword.py` 即可确认。
- 4.0.3 的同类补丁也做了（`lab\pico\patched\`，7 个库），但 4.0.x 用 4.0.0 模型，配不上你这条 2.2.0 的 .ppn，一般用不到。
- 若 `pip show pvporcupine` 显示 3.0.x/4.0.x 而你又不想换版本，说一声，按同样思路把 3.0.x 的库也补上。
