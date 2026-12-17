# pvporcupine 3.0.5 树莓派 / aarch64 激活绕过（cortex-a53-aarch64）

对应包：`packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/`

> 2026-12-18 实测（206，aarch64，CPU part `0xd03` → cortex-a53-aarch64，pvporcupine 3.0.5）：
> 替换前 `create()` 抛 `PorcupineActivationRefusedError`（`00000136`）；
> 替换后 4 个树莓派 v3 中文词全部创建成功并真实命中：
> 可莉可莉（0.5 灵敏度 1/4，**0.7 灵敏度 4/4**）、派蒙 4/4、蛋卷 2/4、魔镜 4/4，负样本 0 误触。
> 唯一没测的 `派蒙派蒙_zh_linux_v3_0_0.ppn` 是 **linux（x86_64）** 平台，树莓派库不认，需 Linux x86_64 环境单独验证。

## 补丁点（只改 4 字节）

| 项目 | 值 |
|---|---|
| 文件 | `lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so`（155,240 字节） |
| 文件偏移 | `0xC954`（本 ELF 里 vaddr == 文件偏移） |
| 原指令 | `f5 03 00 2a` → `mov w21, w0` |
| 改后 | `15 00 80 52` → `mov w21, #0`（`movz w21, #0`） |
| 位置 | `pv_porcupine_init` 内，许可管理器 `bl 0xa280` 之后 |

上下文：

```
c950: bl  0xa280          ; license / activation manager（x0=struct, x1=AccessKey）→ w0 = status
c954: mov w21, w0         ; ← 改成 mov w21, #0
...（清理临时结构）
c988: cbz w21, 0xc698     ; status==0 才进入成功路径
```

把状态强行清零后 `cbz w21` 必然走成功分支，等价于 4.0.3/3.0.5 Windows 的 `je → jmp`。

- 原版 sha256：`b8f20813a93db3f1d77e38c59f4434756df94eb4afd6d8a131fd71e7feebe46a`
- 补丁 sha256：`154c2110d70c7e3e81a567184dc7b4994754b8376976d91c793ba1369bc32d14`

## 安装

```bash
pip3 install pvporcupine==3.0.5
cd packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass
sh apply_pi305.sh
python3 test_smoke.py \
    ../zh_wakewords/v3_raspberry-pi/派蒙_zh_raspberry-pi_v3_0_0.ppn \
    ../zh_wakewords/v3_windows/porcupine_params_zh.pv
# 期望：CREATE_OK sample_rate=16000 frame_length=512 version=3.0.0
```

`apply_pi305.sh` 会校验 pvporcupine 版本为 3.0.5、识别 `CPU part 0xd03`，把对应 `.so` 备份为 `.bak.<时间>` 后替换。
其它 aarch64 CPU（a72 / a76）以及 32 位 ARM 尚未做 3.0.5 补丁。

## 回滚

```bash
PKG=$(python3 -c "import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))")
cp "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so.bak."* "$PKG/lib/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so"
```
