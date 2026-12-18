# LX06 小爱音箱（armv7l / glibc 2.25）arm32 Porcupine 实测记录

- 测试日期：2026-12-18（交付包 `lx06_arm32_ppn_2026-12-18.zip` 的结论）
- 独立复验：2026-12-19（逐文件哈希 + 全量重跑 + 每条 wav 独立进程复测）
- 一页汇报版：[`lx06-arm32-ppn-report.html`](lx06-arm32-ppn-report.html)（同步发布于 wakeword-report 站点）

## 设备与环境

| 项 | 值 |
|---|---|
| 设备 | LX06 小爱音箱（open-xiaoai，`192.168.2.172`），ROM 1.94.41，内核 4.9.61（aarch64 内核 + **32-bit armhf 用户态**） |
| CPU / libc | 4× Cortex-A53（armv7l）· glibc **2.25**（`libc-2.25.so`） |
| 内存 / 存储 | RAM 118,760 KB（复验时 MemAvailable ≈ 33 MB；播歌时仅 23–26 MB）· `/data`（UBI）13,644 KB 仅余 **1.7 MiB**（86% 已用）· `/tmp` tmpfs 余 54 MiB（占 RAM） |
| 现行唤醒链 | `/data/lx06-kws/kws`（sherpa-onnx 文本 KWS）+ `/data/lx06-xz/gate.sh`，本次测试**未改动**；测试文件放 `/tmp`，测完已清理 |
| 测试方法 | 16 kHz 单声道 512 帧，`sensitivity = 0.5`，`pv_porcupine_process() >= 0` 记 HIT；每条 wav 单独起进程（避免同进程状态残留）；词表与 wav 为交付包 `stage` 原件 |

## 一句话结论

| 引擎（arm32 cortex-a53 库） | 免 Key | 激活绕过 | 可用词 | 正样本命中（TTS） |
|---|---|---|---|---|
| **1.9.5** 原版 · 57,592 B | ✅ 是（API 无 AccessKey 参数） | 无需补丁（0 字节差异） | 15 个官方英文内置词（raspberry-pi / beaglebone 同词表） | **39/40** ×2（仅 grapefruit 第 2 条漏） |
| **3.0.5** 补丁版 · 145,736 B | ❌ 需 Key 形参（补丁后不校验） | 1 字节（文件 `0xC783`） | v3 英文 16 内置 40/42 · hi-moss 3/3 · 社区中文 2/4 词 · hey-pipi 3/3 + hey-pee-dar 4/5 | **54/63** |
| **4.0.3** 补丁版 · 183,120 B | ❌ 需 Key 形参（补丁后不校验） | 1 字节（文件 `0xE497`） | **官方中文四词 13/13** · v4 英文 16 内置 40/42 | **53/55** |
| 2.2.1 原版 · 132,948 B | ❌ | 原库需 GLIBC_2.28；改 2 处 verneed 后可加载 | 只认 2.x 词；第 4 组的两词实为 **v3.0.0** 格式 → 用不上 | — |

**版本怎么选：要中文选 4.0.3（官方中文四词全命中，13/13）；3.0.5 只为 hey-pee-dar / hi-moss 等保留；1.9.5 赢在免 Key 零改动，但只有 15 个通用英文词。**

---

## 一、激活绕过补丁（arm32 cortex-a53，ELF32 armhf）

| 库 | 指令地址 | 改动字节 | 原字节 → 改后 | 原指令 → 改后 | 原理 |
|---|---|---|---|---|---|
| 3.0.5 | `0xC780` | `0xC783` | `e1` → `e3`（指令 `e1 a0 a0 00` → `e3 a0 a0 00`） | `mov r10, r0` → `mov r10, #0` | `pv_porcupine_init` 里 `bl 0x9AE8`（许可校验）返回后把结果清零，随后 `cmp r10,#0; beq 0xC428` 必走成功分支 |
| 4.0.3 | `0xE494` | `0xE497` | `e1` → `e3`（指令 `e1 a0 50 00` → `e3 a0 50 00`） | `mov r5, r0` → `mov r5, #0` | 同理：`bl 0x7834` 返回后清零 r5，`cmp r5,#0; beq 0xE10C` 必走成功分支 |
| 1.9.5 | — | — | — | 无补丁 | 1.9 引擎无 AccessKey/激活层，纯离线 |

- 补丁库 SHA-256（交付包版本）：
  - 3.0.5 patched `7cbab4e85abd7b956ac61d85f06e3925685fff5d1e0f3fb8d60fc3768f6b275b`
  - 4.0.3 patched `d631dfe9264e18984be07fb1d37d5cce88ea8789a7ceea6aefe320f65b3a2ed6`
  - 1.9.5 原版 `cfd8b3fc9f6cfc864d815390c105ae48d83a3840856feed69469c0fc6dba1968`
- ⚠ **补丁策略差异**：交付包保留许可校验调用、只把返回值清零 → init 仍会发起联网校验，错误栈里留 `[ERROR] Forbidden`，离线时有超时延迟（日志可见）。做常驻监听建议改成**跳过调用**：
  - 3.0.5：把 `0xC778: bl 0x9AE8` 改成 `mov r0, #0`（`E3B00000`，4 字节）→ `pv3.0.5_skip.so`，SHA-256 `69a51f69a2d9cb045267f87afdaae898f34141b31b31e1b4f1e3617fdafd9591`；实测同样 `LOAD_OK`、命中且无 `Forbidden`
  - 4.0.3：同理把 `0xE48C: bl 0x7834` 改成 `mov r0, #0`（尚未单独出产物，接入时再做）
- **2.2.1 arm32 GLIBC 兼容补丁**（备用，实际用不上）：原库只多要求 `GLIBC_2.28` 的 `mkdir` / `fcntl`。把 `.gnu.version_r` 的 `GLIBC_2.28` 辅助项改写成 `GLIBC_2.4` 克隆（name/hash 指向 `GLIBC_2.4`）并把 `fcntl`（dynsym #39）的版本索引 4→2，产物 `pv2.2.1_glibc225.so`，SHA-256 `b4af746681e41360f278b093994c63e72b9873e65e7b8711120d6ef7da9c71f6`，在 LX06 上可 `LOAD_OK`。但第 4 组的 `hey-pipi` / `hey-pee-dar` 是 **v3.0.0** 格式（2.2.1 库报 `keyword file is 3.0.0 while library is 2.2.0`），所以 2.x 库对现有词表没有用途。

## 二、体积与部署开销（LX06 上真正占多少）

| 文件 | 大小 |
|---|---|
| `libpv_porcupine.so`（1.9.5 / 3.0.5 / 4.0.3，cortex-a53） | 56.2 KiB / 142.3 KiB / 178.8 KiB |
| 英文模型 `porcupine_params.pv`（1.9.5 / 3.0 / 4.0） | 984,650 / 984,948 / 984,948 B（≈ 0.94 MiB） |
| 中文模型 `zh_v3.0 / zh_v4.0 porcupine_params_zh.pv` | 986,339 B（≈ 0.94 MiB，两版同尺寸） |
| `.ppn` 词文件 | 2.8–15.7 KiB/词（v4 官方中文四词 3.6–10.1 KiB） |

- **4.0.3 中文单语种全套** = 库 179 KiB + 模型 963 KiB + 4 词 27 KiB + loader 6.6 KiB ≈ **1.13 MiB**（3.0.5 ≈ 1.10 MiB，1.9.5 ≈ 1.01 MiB）。
- 库的 `NEEDED` 只有 `libc.so.6 / libm.so.6 / libpthread.so.0`，LX06 全自带，**不需要额外装任何库**。
- **存储是瓶颈**：`/data` 仅余 1.7 MiB，整套 1.13 MiB 放得下但只剩约 0.6 MiB；`/tmp` 是 tmpfs（余 54 MiB，但要吃 RAM）。运行时内存增量估计 **1.5–2 MB**（模型 ~1 MB + 库镜像 ~0.2 MB + 堆/缓冲；4.0.3 实测 RSS 尚未单独测）。

## 三、逐组实测结果（每条 wav 独立进程，灵敏度 0.5）

| 组 | 引擎 / 参数 | 词 | 命中 | 漏检 / 备注 |
|---|---|---|---|---|
| v19 | 1.9.5 原版 + en 1.9 | 15 英文内置（raspberry-pi） | **39/40** | `tts5_grapefruit2.wav` |
| bb19 | 1.9.5 原版 + en 1.9 | 15 英文内置（beaglebone，同词表） | **39/40** | 同上（两平台逐条一致） |
| v3x | 3.0.5 补丁 + en 3.0 | 16 英文内置 | **40/42** | alexa `tts5_alexa_slow.wav`；ok google `tts2_okgoogle.wav` |
| v3h | 3.0.5 补丁 + en 3.0 | hi-moss（v3.0.0） | **3/3** | — |
| v3z | 3.0.5 补丁 + zh 3.0 | 社区中文 4 词（可莉可莉/派蒙/蛋卷/魔镜） | **4/10（2/4 词）** | 可莉可莉 0/3、派蒙 0/2；魔镜漏 `tts5_mojing.wav` |
| c2 | 3.0.5 补丁 + en 3.0 | hey-pipi / hey-pee-dar（v3.0.0 格式） | **7/8** | hey-pee-dar 漏 `heypeedar_slow.wav` |
| v4e | 4.0.3 补丁 + en 4.0 | 16 英文内置 | **40/42** | 与 v3x 相同两条 |
| v4z | 4.0.3 补丁 + zh 4.0 | **官方中文四词 你好 / 咖啡 / 水饺 / 豪猪** | **13/13** | 4 词全部 100% |
| neg2 | 3.0.5 补丁 | hey-pipi / hey-pee-dar 听 `tts2_alexa2.wav`（Alexa） | 0/2 | 反向交叉测试 |
| neg1 | 1.9.5 原版 | v1.5.0 旧格式（`americano_raspberrypi.ppn` / `avocado_raspberrypi.ppn`） | LOAD_ERR | `keyword file is '1.5.0' while the library is '1.9.0'` |

**汇总**：共 202 条记录 = 200 条 wav 评测（185 HIT / 15 MISS，92.5%）+ 2 条旧格式加载失败。

### 4.0.3 官方中文四词（v4z，13/13）

| 词 | 命中 | wav |
|---|---|---|
| 你好 | 4/4 | tts2_nihao_slow · tts2_nihao_twice · tts5_nihao_slow2 · tts5_nihao_twice2 |
| 咖啡 | 3/3 | tts2_kafei · tts2_kafei2 · tts5_kafei_slow |
| 水饺 | 3/3 | tts2_shuijiao · tts2_shuijiao2 · tts5_shuijiao_slow |
| 豪猪 | 3/3 | tts2_haozhu · tts5_haozhu_slow · tts5_haozhu2 |

### 3.0.5 社区中文四词（v3z，2/4 词）

| 词 | 命中 | 备注 |
|---|---|---|
| 蛋卷 | 2/2 | 可用 |
| 魔镜 | 2/3 | 漏 `tts5_mojing.wav`，连读 `tts5_mojingmojing.wav` 命中 |
| 可莉可莉 | **0/3**（复验修正） | 交付 CSV 记 1/3（kelikeli2 HIT）为同进程状态残留误报，见第四节 |
| 派蒙 | 0/2 | 与 aarch64（Pi 206）结论一致，样本不足 / 模型偏弱 |

### 英文内置词（逐词明细）

- 1.9.5（v19 / bb19 相同）：alexa 3/3 · americano 3/3 · blueberry 2/2 · bumblebee 2/2 · computer 3/3 · **grapefruit 1/2** · grasshopper 1/1 · hey google 3/3 · hey siri 3/3 · jarvis 3/3 · ok google 5/5 · pico clock 1/1 · picovoice 2/2 · porcupine 4/4 · terminator 3/3
- 3.0.5（v3x）= 4.0.3（v4e）：alexa 2/3 · americano 3/3 · blueberry 2/2 · bumblebee 2/2 · computer 3/3 · grapefruit 2/2 · grasshopper 1/1 · hey barista 2/2 · hey google 3/3 · hey siri 3/3 · jarvis 3/3 · **ok google 4/5** · pico clock 1/1 · picovoice 2/2 · porcupine 4/4 · terminator 3/3

### hey-pipi / hey-pee-dar 补充负样本（2026-12-18 自测）

3.0.5 skip-license 补丁库 + 灵敏度 0.5，edge-tts 多音色：

| 测试集 | hey-pipi | hey-pee-dar |
|---|---|---|
| 正样本「Hey PiPi.」/「Hey Pee Dar.」8 音色 | 6/8 | **8/8** |
| 正样本（交付包 3–5 条） | 3/3 | 4/5 |
| 中性英文长段 8 音色 × ~40 s（≈ 5.5 分钟） | 0 误触 | **0 误触** |
| 「Hey Pippa」4 音色 | 4/4 误触 | 0 |
| 「Hey Peppa」8 音色 | 6/8 误触 | 0 |
| 「Hey People」4 音色 | 1/4 误触 | 0 |
| 「Hey Pepper」4 音色 | 1/4 误触 | 0 |
| 「Hey Peter」4 音色 | 0 | 1/4 误触 |

→ `hey-pee-dar` 明显更稳（可作候选）；`hey-pipi` 判定过宽（Peppa / Pippa 都能叫醒），不建议用。

## 四、独立复验（2026-12-19）

1. **文件完整性**：`SHA256SUMS.txt` 166 个文件全部匹配（命令行直校 158 个；8 个中文名 ppn 在 Git Bash 下按内容逐个算哈希确认一致）。
2. **全量重跑**：把交付包原始 `stage` / `stage2` 推回 LX06 重跑 77 个 run，与原始 `out_arm32.log` / `out_arm32_stage2.log` 逐条对比（加载状态、每条 wav 的 HIT/MISS、帧号）：**0 差异**。
3. **每条 wav 单独起进程**复测 200 条：**185 HIT / 15 MISS**。与交付 CSV 仅 1 处不同：
   - `可莉可莉` × `tts5_kelikeli2.wav`：交付 HIT frames=24 → 独立进程连测 8 次全部 MISS；同进程按 `tts5_kelikeli.wav → tts5_kelikeli2.wav → tts5_kelikeli3.wav` 顺序喂则 HIT → **`pvload` 同进程多 wav 复用同一对象导致检测状态残留的误报**，不是该词真的被检出。
   - 修正后：社区中文 v3.0.0 = **2/4 词可用**（蛋卷、魔镜）；总 HIT 186 → **185/200**。
4. 除上述 1 条外，其余 199 条结果全部可复现；交付包的补丁偏移、字节、pvload ABI（nokey / key / key4）均与 README 一致。
5. 测试完毕已清理设备 `/tmp` 下全部测试文件；`/data/lx06-kws/kws`、`/data/lx06-xz/gate.sh` 未改动。

## 五、版本怎么选与部署建议

1. **要中文 → 选 4.0.3**：官方中文四词 13/13 是唯一"官方词 + 全命中"的组合。推荐 **水饺 / 豪猪**，避开高频词「你好」（通话、对话开头太常见，误触风险高）。灵敏度 0.4–0.5。
2. **3.0.5 只为少数词保留**：hey-pee-dar（负样本 0 误触、8/8 检出）、hi-moss（3/3）；社区中文四词质量明显弱于官方（2/4 词）。
3. **1.9.5 免 Key 零改动**：39/40，但 15 个全是通用英文词（alexa / hey google / computer…），播歌和日常对话误触风险高，只适合试验/演示，不适合当主唤醒。
4. **资源与落盘**：4.0.3 全套装 ≈ 1.13 MiB，库只比 3.0.5 大 37 KiB；LX06 `/data` 只剩 1.7 MiB，部署前要规划（清 `/data` 或放 `/tmp` 占内存）；播歌时 MemAvailable 仅 23–26 MB，常驻监听的实测 RSS/稳定性待补。
5. **待办**：4.0.3 官方中文词在 LX06 上的负样本 / 播歌误触实测；4.0.3 skip-license 补丁（`bl 0x7834 → mov r0,#0`）；接入常驻监听与 `gate.sh` 触发。

## 六、来源

- 交付包原件归档于仓库根目录：`lx06_arm32_ppn_2026-12-18.zip`（7.5 MB，含 166 文件：`libs/` 补丁库与 `patch_arm32.py`、`loader/pvload`、`stage/run.sh`、`results_arm32.csv/.md`、`logs/`）；另见根目录 `ppn_1.9_all.zip`（1.9 全量词包，1.9 MB）。
- 本文数字均按 2026-12-19 独立复验口径修正（可莉可莉 1 条误报）。
- 3.0.5 arm32 激活绕过与 hey-pipi / hey-pee-dar 负样本为 2026-12-18 在同一台 LX06 上的自测。
