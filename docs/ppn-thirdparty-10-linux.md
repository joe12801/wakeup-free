# 第三方 10 个 `.ppn` 全平台实测（Windows / Android / Linux x86_64 / Linux aarch64）

> 测试日期：2026-12-18。样本为 `docs/ppn_thirdparty_10.zip`（10 个第三方仓库里的 `.ppn`）。
> 本轮补齐了此前缺的两块：**Linux x86_64 补丁库**（pvporcupine 2.2.1 / 3.0.5 / 4.0.3）和 **Linux aarch64（树莓派）实机**（jd73）。
> 结论：10 个文件里 **9 个至少在一个平台可用**，只有 `Hello-My-Car_en_mac_v3_0_0.ppn`（macOS v3.0.0）因没有 macOS 机器/补丁库未测。
> `keyword.ppn` 与 `keyword_linux.ppn` 字节完全相同（sha256 `3fa120d9…5fcc`），按 1 个算。

---

## 1. 测试环境

| 机器 | 系统 / 架构 | CPU | 内存 | glibc | Python | 用途 |
|---|---|---|---|---|---|---|
| 本机 | Windows x64 | — | — | — | 3.13 | Windows 3.0.5 / 2.2.1 / 4.0.3 补丁引擎 |
| CC10 | Android | — | — | — | — | Android 2.2.1（全部失败，平台不符） |
| `jd81.994938.xyz` | Debian 13 trixie · x86_64 | AMD EPYC 7551（2 核） | 962 MB | 2.41 | 3.13.5 | Linux x86_64 实机 |
| `jd73.994938.xyz` | Debian 13 trixie · aarch64 | Neoverse-N1（CPU part `0xd0c`，1 核） | 5.8 GB | 2.41 | 3.13.5 | Linux aarch64 实机（树莓派 aarch64 补丁库） |

- 测试灵敏度统一 **0.5**；语料全部为 edge-tts 合成 + ffmpeg 转 16 kHz 单声道 s16。
- jd73 为通用 aarch64（非树莓派），`pvporcupine/_util.py` 的 `_pv_linux_machine()` 只认树莓派 CPU part；测试时把未知 aarch64 CPU 的 `raise NotImplementedError("Unsupported CPU…")` 改为 `return 'cortex-a53-aarch64'`，再加载树莓派 aarch64 补丁 `.so`。真机（206 / 树莓派）无需改此文件。
- 4.0.3 的 Linux wheel `import pvporcupine` 需要 `requests`（`apt-get install python3-requests`），2.2.1 / 3.0.5 不需要。

## 2. Linux x86_64 激活绕过补丁（新增）

同版本 Linux x86_64 库与 Windows DLL 结构同源，补丁点位于 `pv_porcupine_init` 内 license 校验返回值判定处：

| 版本 | `pv_porcupine_init` | license 调用点 | 判定点 / 原字节 | 改后字节 | 目标（成功路径） | 补丁后 `.so` sha256 |
|---|---|---|---|---|---|---|
| 2.2.1 | `0x96b0` | `0xb5b6: call 0x88b0` | `0xb5bf: 0f 85 a0 00 00 00`（jne 失败分支） | `e9 9b fb ff ff 90` | `0xb15f`（`xor r15d,r15d`） | `65225064083f08c9…26299696` |
| 3.0.5 | `0xcd80` | `0xf3a3: call 0xc700` | `0xf3df: 0f 84 0c fc ff ff`（je 失败分支） | `e9 0d fc ff ff 90` | `0xeff1` | `a80b38bf89291995…e3c8224f` |
| 4.0.3 | `0x161b0` | `0x18209: call 0x114c0` | `0x1824c: 0f 84 cb fa ff ff`（je 失败分支） | `e9 cc fa ff ff 90` | `0x17d1d` | `9dec7f3ef4587e62…51ce9021` |

- 原库 sha256（Linux x86_64）：2.2.1 `9a71a246…69173cbe`、3.0.5 `2844ebb4…f7adce4`、4.0.3 `32d73279…21ad0bad`。
- 实机验证（jd81）：2.2.1 → `INIT_OK 2.2.0 16000 512`；3.0.5 → `INIT_OK 3.0.0 16000 512`；4.0.3 → `INIT_OK 4.0.0 16000 512`。
- 补丁库与安装脚本：`packages/porcupine_linux_x86_64_bypass/`（`apply_linux.sh` 自动按已装 `pvporcupine` 版本替换并备份）。

## 3. 10 个 `.ppn` 的完整平台矩阵

| 文件 | 大小 | 真实平台 / 版本 | 唤醒词 | Windows | Linux x86_64 | Linux aarch64（树莓派） | Android CC10 2.2.1 | 结论 |
|---|---:|---|---|---|---|---|---|---|
| `Wakeup.ppn` | 17,860 | Windows · v3.0.0 · 中文 | 你好小爱 | ✅ 3.0.5 补丁 + `zh_v3.0` | ❌ 平台不符 | ❌ 平台不符 | ❌ | 仅 Windows（见 `voicexiaoai-wakeup-ppn.md`） |
| `Hey-Loki.ppn` | 2,812 | Windows · v3.0.0 · 英文 | Hey Loki | ✅ 3.0.5 补丁 | ❌ 平台不符 | ❌ 平台不符 | ❌ | 仅 Windows |
| `keyword_windows.ppn` | 2,712 | Windows · v2.2.0 · 韩文 | 도깨비야 | ✅ 2.2.1 补丁 + `ko_v2.2` | ❌ 平台不符 | ❌ 平台不符 | ❌ | 仅 Windows |
| `hey-glad-os_en_linux_v2_2_0.ppn` | 3,172 | **Linux x86_64** · v2.2.0 · 英文 | Hey GLaDOS | ❌ 平台不符 | ✅ **2.2.1 补丁**（本轮） | ❌ 平台不符（本轮对照） | ❌ | 仅 Linux x86_64 |
| `keyword.ppn` | 2,712 | **Linux aarch64（树莓派）** · v2.2.0 · 韩文 | 도깨비야 | ❌ 平台不符 | ❌ 平台不符 | ✅ **2.2.1 补丁 + `ko_v2.2`**（本轮） | ❌ | 仅 Linux aarch64 |
| `keyword_linux.ppn` | 2,712 | 同 `keyword.ppn`（字节完全相同） | 도깨비야 | ❌ | ❌ | ✅ 同上（本轮） | ❌ | 同上（重复文件） |
| `hey-pipi.ppn` | 2,812 | **Linux aarch64（树莓派）** · v3.0.0 · 英文 | Hey PiPi | ❌ 平台不符 | ❌ 平台不符（本轮 3.0.5 验证） | ✅ **3.0.5 补丁**（本轮） | ❌ | 仅 Linux aarch64（误触高，见 §4） |
| `hey-pee-dar.ppn` | 3,040 | **Linux aarch64（树莓派）** · v3.0.0 · 英文 | Hey Pee Dar | ❌ 平台不符 | ❌ 平台不符（本轮 3.0.5 验证） | ✅ **3.0.5 补丁**（本轮） | ❌ | 仅 Linux aarch64 |
| `EduPin.ppn` | 4,096 | **Linux aarch64（树莓派）** · v3.0.0 · 英文 | EduPin | ❌ 平台不符 | ❌ 平台不符（本轮 3.0.5 验证） | ✅ **3.0.5 补丁**（本轮） | ❌ | 仅 Linux aarch64 |
| `Hello-My-Car_en_mac_v3_0_0.ppn` | 4,660 | **macOS** · v3.0.0 · 英文 | Hello My Car | ❌ 平台不符 | ❌ 平台不符 | ❌ 平台不符 | ❌ | ⏳ 未测（缺 macOS 机器/补丁库） |

- 关键更正：`hey-pipi.ppn` / `hey-pee-dar.ppn` / `EduPin.ppn` 经 2.2.1 引擎读取报 **`File is 3.0.0 while library is 2.2.0`**，并非此前推断的 v2.x；它们在 Windows 与 x86_64 Linux 的 3.0.5 上均报 `incorrect format or belongs to a different platform`，在 aarch64 3.0.5 上才加载成功。
- `keyword.ppn` / `keyword_linux.ppn` 在 x86_64 2.2.1 报平台不符，在 aarch64 2.2.1 上 `INIT_OK 2.2.0`，确认为**树莓派 aarch64** 平台（文件名里的“linux”是相对 Windows 说的）。
- 3.0.5 和 4.0.3 加载 `keyword*.ppn` 报版本不符（2.2.0 vs 3.0.0/4.0.0）。
- **Android 补测（2026-12-18 后续）**：Android 2.2.1（`armeabi-v7a` 补丁，MI 5s Plus `app_process32`）与 Android 4.0.2（`arm64-v8a` 补丁，`app_process64`）上这 10 个同样 **10/10 平台不符**，即 10 个里没有 Android 平台词；Android 端 512 词全量扫描仅官方中文 Android v4 四词可用。详见 [`ppn-android.md`](ppn-android.md)。

## 4. 真实语音 / TTS 命中明细（本轮 Linux）

### 4.1 Linux x86_64 · `hey-glad-os_en_linux_v2_2_0.ppn`（2.2.1 补丁，英文默认参数，29 条 wav）

| 类别 | 文本 | 命中 |
|---|---|---:|
| 正例单词 | Hey GLaDOS. | **4/5**（缺 en-GB-RyanNeural） |
| 正例句内 | Hey GLaDOS, what's the weather? / …open the pod bay doors. | **4/6**（Aria 两句均未中；Guy/Jenny 全中） |
| 近音负例 | Hey Gladis. / Hey Gladys. / Hey Glad OS. | **3/3 · 3/3 · 3/3**（全部误触 ⚠️） |
| 近音负例 | Hey Gladus. / Hey Glass. / GLaDOS. | 0/3 · 0/3 · 0/3 |

> 该模型对 “Hey Glad-” 开头非常敏感（Gladis/Gladys/Glad OS 全误触），实际使用误唤醒风险高；若启用请配合后续二次校验。

### 4.2 Linux x86_64 · `派蒙派蒙_zh_linux_v3_0_0.ppn`（3.0.5 补丁，`zh_v3.0`，35 条 wav）

| 类别 | 文本 | 命中 |
|---|---|---:|
| 正例单词 | 派蒙。 | **3/7**（Yunjian / Xiaoyi / Yunyang） |
| 正例单词 | 派蒙派蒙。 | **5/7**（Xiaoxiao / Xiaoyi / Yunjian / Xiaobei / Xiaoni；缺 Yunxi / Yunyang） |
| 正例句内 | 派蒙派蒙，帮我放首歌。 | **2/3**（Xiaoxiao / Xiaoyi；缺 Yunjian） |
| 正例句内 | 派蒙，今天天气怎么样？ | 0/3 |
| 负例 | 派大星 / 排满 / 白马 / 派蒙派 / 你好（共 15 条） | **0/15** |

> 说明该文件是 `zh_wakewords` 里“Linux x86_64 平台未测”的那个 v3 词，本轮补齐。单念“派蒙”也有部分命中，但完整“派蒙派蒙”句内更稳。

### 4.3 Linux x86_64 · 官方中文 Linux v4.0.0 四词（4.0.3 补丁 + `zh_v4.0`，70 条 wav）

样本：每词 7 音色单念 + 2 句 × 3 音色句内 + 9 组近音负例 × 2 音色。

| 词（文件） | 单词命中 | 句内命中 | 误触（负例） |
|---|---:|---:|---|
| 你好 (`nihao_linux.ppn`) | **7/7** | **5/6**（天气 3/3，放歌 2/3） | `尼好。` 2/2（同音不同字，合理） |
| 咖啡 (`coffee_linux.ppn`) | **6/7** | **4/6**（2/3 + 2/3） | `卡飞。` 2/2、`咖啡厅。` 1/2 |
| 水饺 (`dumpling_linux.ppn`) | **7/7** | **6/6** | `水脚。` 2/2、`睡觉。` 1/2 |
| 豪猪 (`porcupine_linux.ppn`) | **7/7** | **6/6** | `毫猪。` 2/2、`豪竹。` 2/2 |

- 四词交叉互听：每个词在另外三个词的全部样本上 **0 误触**。
- `你好吗。` / `和好。` 等 0 误触；误触集中在同音/近音字词，和 Windows 4.0.3 的官方 v4 结论一致。
- 这 4 个词此前只能在 Windows 4.0.3 上跑；现在 **Linux x86_64 4.0.3 补丁库**同样可用。

### 4.4 Linux aarch64 · `keyword.ppn` / `keyword_linux.ppn`（2.2.1 补丁 + `ko_v2.2`，38 条 wav）

| 类别 | 文本 | 命中 |
|---|---|---:|
| 正例单词 | 도깨비야. | **3/3** |
| 正例句内 | 도깨비야, 일어나. / 도깨비야, 공부 시작하자. / 도깨비야, 불 켜줘. | **9/9** |
| 部分匹配 | 깨비야. | **3/3**（不带 도 也触发 ⚠️） |
| 负例 | 도깨비. / 헤이 도깨비. / 안녕 도깨비. / 도깨비 봇. / 도깨비봇. | 0/3 · 0/3 · 0/3 · 0/3 · 0/3 |
| 负例句 | 도깨비 방망이. / 안녕하세요. / 오늘 날씨 어때? / 고마워. | **0/8** |

> 与 Windows 上的 `keyword_windows.ppn`（同唤醒词、同 ko_v2.2）结果完全一致：正例与句内全中，但 `깨비야` 单独也会触发。

### 4.5 Linux aarch64 · `hey-pipi.ppn`（3.0.5 补丁，英文默认参数，48 条 wav）

| 类别 | 文本 | 命中 |
|---|---|---:|
| 正例单词 | Hey PiPi. | **5/5** |
| 正例句内 | Hey PiPi, turn on the light. / …what's the weather? | **4/4** |
| 近音负例 | Hey Pippi. / Hey Pippy. / Hey Peepy. / Hey P. D. / Hey Peedee. | **2/2 · 2/2 · 2/2 · 2/2 · 2/2**（全部误触 ⚠️） |
| 负例 | Hey Peter. / Hey Pee Dar.（1/5 误触） | 0/2 |

> 模型区分度很差：几乎所有 “Hey P…” 都触发，不建议正式启用，除非再叠一层上下文校验。

### 4.6 Linux aarch64 · `hey-pee-dar.ppn`（3.0.5 补丁，48 条 wav）

| 类别 | 文本 | 命中 |
|---|---|---:|
| 正例单词 | Hey Pee Dar. | **5/5** |
| 正例句内 | Hey Pee Dar, turn on the light. / …what's the weather? | **4/4** |
| 负例 | 8 组近音（Pippi/Pippy/Peepy/P. D./Peter/Peedee/EduPing/Eh doo pin） | **0/16** |
| 交叉 | Hey PiPi 全部样本 | 0/9 |

> 10 个里区分度最好的英文自定义词之一。

### 4.7 Linux aarch64 · `EduPin.ppn`（3.0.5 补丁，48 条 wav）

| 类别 | 文本 | 命中 |
|---|---|---:|
| 正例 | EduPin. | **5/5** |
| 正例 | Hey EduPin. | **5/5** |
| 正例（韩文拼读） | 에듀핀. / 에듀 핀. | **2/2 · 2/2** |
| 近音负例 | EduPing. / Eh doo pin. | **2/2 · 2/2**（同音/近音误触 ⚠️） |
| 负例 | Hey Pippi/Pippy/Peepy/P. D./Peter/Peedee | 0/10（其中 `peedar_word` 的 Hey Pee Dar 0/5） |

> 只喊 `EduPin` 或 `Hey EduPin` 都能触发（唤醒词为 `EduPin`，`Hey ` 前缀不影响）；韩式发音同样有效。

## 5. 复现

```bash
# Linux x86_64：
sh packages/porcupine_linux_x86_64_bypass/apply_linux.sh      # 按已装 pvporcupine 版本替换 lib/linux/x86_64
python3 packages/porcupine_linux_x86_64_bypass/test_smoke.py \
        <xxx.ppn> <对应 params.pv>                            # 应输出 CREATE_OK version=...

# Linux aarch64（非树莓派通用 ARM 需临时改 _util.py 的 CPU part 回退，见 §1）：
sh packages/porcupine_3.0.5_raspberry-pi-aarch64_bypass/apply_pi305.sh
sh packages/porcupine_2.2.x_activation_bypass/raspberry-pi/cortex-a53-aarch64/…  # 2.2.1 替换
```

本轮测试使用的 Linux 补丁库打包在 `packages/porcupine_linux_x86_64_bypass/`：

```text
packages/porcupine_linux_x86_64_bypass/
├─ apply_linux.sh                     # 按已装 pvporcupine 版本自动替换并备份
├─ test_smoke.py                      # CREATE_OK 冒烟
└─ x86_64/
   ├─ 2.2.1/libpv_porcupine.so
   ├─ 3.0.5/libpv_porcupine.so
   └─ 4.0.3/libpv_porcupine.so
```

## 6. 仍缺

- `Hello-My-Car_en_mac_v3_0_0.ppn`：macOS 平台 v3.0.0，需要 macOS 机器（或 GitHub Actions `macos-*` runner）和 macOS 3.0.5 激活绕过库；
  目前尚未制作 macOS 补丁库，`pvporcupine` 的 macOS 轮子为 `.dylib`（x64 / arm64 两套）。
- 全部结果基于合成语音（edge-tts）与 0.5 灵敏度；真人距离/噪声表现未测。
