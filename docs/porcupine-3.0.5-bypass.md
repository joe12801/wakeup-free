# pvporcupine 3.0.5 激活绕过（Windows + 树莓派 aarch64）

pvporcupine **3.0.5** 原版同样在 `create()` 时联网向官方激活，旧 key 会报 `PorcupineActivationRefusedError`
（`Picovoice Error (code 00000136)`）。两条 3.0.5 补丁与 4.0.3 / 2.2.x 的思路相同：**把许可管理器的返回值判定改成无条件成功**，
让 `_v3_0_0.ppn` 的中文词（小华佗 / 助手 / 你好北北 / 可莉可莉 / 派蒙 / 蛋卷 / 魔镜）在无有效 AccessKey 下也能用。

- Windows x64：见 `packages/porcupine_3.0.5_windows_bypass/`（改动 6 字节；也内置于 `packages/wakeword_windows/engines/3.0.5/`）
- Linux aarch64 cortex-a53-aarch64：见 `packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/`（改动 4 字节）

## 一、实测结果（2026-12-18）

| 环境 | 库 | 补丁前 | 补丁后 |
|---|---|---|---|
| Windows x64，pvporcupine 3.0.5 | `libpv_porcupine.dll` | `create()` → `PorcupineActivationRefusedError 00000136` | ✅ `CREATE_OK version=3.0.0`；小华佗 4/4、你好北北 4/4、助手 3/4（4 音色，灵敏度 0.5）；内置 16 个英文词全 4/4 |
| 206 aarch64（CPU part 0xd03），pvporcupine 3.0.5 | `raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so` | 同上报 `00000136` | ✅ `CREATE_OK version=3.0.0`；派蒙 4/4、魔镜 4/4、蛋卷 2/4、可莉可莉 1/4（0.7 灵敏度 4/4） |

完整逐词结果见 [`wakeword-test-report.md`](wakeword-test-report.md)。

## 二、补丁点

### 2.1 Windows x64 `libpv_porcupine.dll`（295,936 字节）

| 偏移 | 原字节 | 改后 | 含义 |
|---|---|---|---|
| `0xCB1E`（RVA `0xD71E`，VA `0x1d634d71e`） | `0f 84 39 fc ff ff` | `e9 3a fc ff ff 90` | `je 0x1d634d35d` → `jmp 0x1d634d35d; nop` |

```
1d634d6e2: callq 0x1d634ac70        ; license manager → eax = status（唯一调用点，4.0.3 是 0xada0）
1d634d6eb: movl  %eax, %r14d
...
1d634d71b: testl %r14d, %r14d
1d634d71e: je    0x1d634d35d        ; ← 补丁
1d634d35d: xorl  %r14d, %r14d       ; 成功路径
```

- 原版 sha256：`2499550ef2412231cf2c5ff77e71624fd6299177e71c36f15a41589441c5849f`
- 补丁 sha256：`e00adb4ed9afef41e1b5bb9fd4e968c3fa3ad388d40c3e70dedab990ecdb081f`

### 2.2 树莓派 aarch64 `cortex-a53-aarch64/libpv_porcupine.so`（155,240 字节）

| 偏移 | 原字节（LE） | 改后（LE） | 含义 |
|---|---|---|---|
| `0xC954` | `f5 03 00 2a` | `15 00 80 52` | `mov w21, w0` → `mov w21, #0`（`movz w21, #0`） |

```
c950: bl  0xa280          ; license manager → w0 = status
c954: mov w21, w0         ; ← 补丁：状态强制清零
...
c988: cbz w21, 0xc698     ; status==0 进入成功路径
```

- 原版 sha256：`b8f20813a93db3f1d77e38c59f4434756df94eb4afd6d8a131fd71e7feebe46a`
- 补丁 sha256：`154c2110d70c7e3e81a567184dc7b4994754b8376976d91c793ba1369bc32d14`

## 三、未覆盖

- 3.0.5 的 **a72 / a76 / 32 位 ARM** 库尚未做补丁；**linux x86_64** 库（用于 `派蒙派蒙_zh_linux_v3_0_0.ppn`）也未做/未测。
- 版本必须匹配：3.0.5 只认 `_v3_0_0.ppn`，且 `.ppn` 平台必须与库一致（Windows 词给 Windows 库，raspberry-pi 词给树莓派库）。
