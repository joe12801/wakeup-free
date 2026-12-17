# MOSS_all（hi-moss 唤醒词 + 2.2.x 补丁库）

对应包：`packages/MOSS_all/`

## 包里有什么

| 文件 | 说明 |
|---|---|
| `hi-moss_en_raspberry-pi_v2_2_0.ppn` | **hi-moss 唤醒词模型**（树莓派 / 英文 / v2.2.0，2644 字节） |
| `wakeword.py` | hi-moss 唤醒脚本（写死旧 AccessKey，补丁版只要求格式合法） |
| `wakeword_multi.py` | 同目录多词脚本：自动加载 `*_en_raspberry-pi_v2_2_0.ppn` |
| `apply_patch.sh` | 一键树莓派补丁脚本（备份 + 按架构替换 `.so`） |
| `pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so` | **过期 + 激活绕过**（206 真机实测通过） |
| `pvporcupine/lib/raspberry-pi/cortex-a72-aarch64/libpv_porcupine.so` | **过期 + 激活绕过**（仅静态核对，未上真机） |
| `pvporcupine/lib/raspberry-pi/{arm11,cortex-a53,cortex-a7,cortex-a72}/libpv_porcupine.so` | 只打了过期补丁（32 位 ARM，激活绕过**未做**，不可用） |
| `MOSS.txt` | MOSS 人设（角色扮演提示词）原文 |
| `SHA256SUMS.txt` | 全部文件校验和（包内相对路径） |

需要 `pvporcupine` **2.2.x**（2.2.0 / 2.2.1 原生库相同）；英文模型不用 `model_path`，中文才需要中文参数。

## 树莓派上怎么用

```bash
python3 -m pip install pvporcupine==2.2.1 pyaudio numpy
cd packages/MOSS_all
sh apply_patch.sh            # 自动备份原库，按架构替换 .so
python3 wakeword.py          # 单句 hi-moss
python3 wakeword_multi.py    # 多词
```

最小验证：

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

同 [`porcupine-2.2.x-bypass.md`](porcupine-2.2.x-bypass.md)。本包的 aarch64 两个 `.so` 与 `packages/porcupine_2.2.x_activation_bypass/` 下的同名文件 **sha256 完全一致**：
`cortex-a53-aarch64` = `9cc21f15…`，`cortex-a72-aarch64` = `5aa2f0fe…`。

## 实测（2026-12-18，192.168.2.206）

206 为 **aarch64，CPU part `0xd03` → cortex-a53-aarch64**：

```
uname -m        aarch64
CREATE_OK sample_rate=16000 frame_length=512 version=2.2.0
process([0]*512): -1
DELETE_OK
```

- 对照：原版 `.so` → `PorcupineActivationRefusedError`；补丁版 → `CREATE_OK`。
- 真实语音：5 种英文 TTS 音色读 “Hi Moss” 全部命中（0.96s ~ 1.06s）；4.97s 普通英文句子与 1s 静音均 0 命中。
- create 时 stderr 的 `[ERROR] This version of Picovoice software is no longer supported...` 可忽略。

## 回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp -r "$PKG/lib/raspberry-pi.bak.<时间>"/* "$PKG/lib/raspberry-pi/"
# 或 pip3 install --force-reinstall --no-deps pvporcupine==2.2.1
```

## 其它

- 32 位 ARM（`uname -m` = `armv7l`/`armv6l`）：暂不可用（激活未绕过 + 依赖 `GLIBC_2.28`）。
- 4.0.3 新版不认 v2.2.0 的 `.ppn`，所以 hi-moss 只能走 2.2.1。
