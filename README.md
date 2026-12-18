# wakeup-free · 破解/离线可用的 Porcupine 唤醒词收集

> 把「Picovoice Porcupine 本地唤醒词」在**无有效 AccessKey** 情况下跑起来所需的补丁库、`.ppn` 唤醒词、测试音频和验证记录集中到一起。
> 全部内容来自本机与测试机（`192.168.2.206`，aarch64）实测，**2026-12-18**；2026-12-19 增加 LX06（`192.168.2.172`，armv7l）arm32 独立复验。

⚠️ **仅供个人设备测试/学习使用，请保持仓库私有，不要公开分发。** `.ppn` 模型、`libpv_porcupine.*` 原生库版权归 Picovoice 及原厂所有；本仓库只保留补丁字节、脚本和验证文档。

---

## 一句话结论

- **Windows**：现在可以直接跑，真实语音已验证命中 → 用 `packages/wakeword_windows/`（绿色目录，不用 pip 装 pvporcupine）。2026-12-18 新包新增 `hi-lucy` 与官方中文 v4 `你好 / 咖啡 / 水饺 / 豪猪`，**8 个 `.ppn` + 2.2.1/4.0.3 各 16 内置词全部 4/4**；⚠️ 新 zip 里 `wakeword_win.py` 漏了 `requests` 占位（4.0.3 预设会崩），**仓库版已修复**。详见 [`docs/moss-ww-report.md`](docs/moss-ww-report.md)。
- **aarch64 Linux / 树莓派 64 位（A53）**：`packages/porcupine_2.2.x_activation_bypass/`（pvporcupine 2.2.1 + 补丁 `.so`，真实语音已验证命中 Hi Moss）；v4 词用 `packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass/`（官方 20 个树莓派词全部 4/4）；v2.1.0 旧词用 `packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/`（2026-12-18 新增，4 字节补丁，16 个官方旧词全 4/4）。
- **MOSS_all 树莓派英文合集**：`packages/MOSS_all/` —— 8 个 v2.2 词（hi-moss / Hello-Kitty / hi-ada / hi-amy / hi-lisa / hi-google / hey-google / google）+ `variants/`（hi-moss B/C、v3.0.0 用 3.0.5、16 个 v2.1 旧词用 2.1.0）；全部实测 4/4、负样本 0。⚠️ `google` 三词互相触发，**只启用一个**。详见 [`docs/moss.md`](docs/moss.md)。
- **官方多语言合集**：`packages/official_ppn_2026-12-18/` —— 48 个 Windows v4 词（9 种语言）+ 20 个树莓派 v4 词；Windows 实测 48/48 加载、42 词全音色命中（6 词部分命中），树莓派 20/20 全 4/4，负样本 0 误触。详见 [`docs/official-ppn.md`](docs/official-ppn.md)。
- **Linux x86_64**：`packages/porcupine_linux_x86_64_bypass/` —— pvporcupine 2.2.1 / 3.0.5 / 4.0.3 三个版本的 Linux x86_64 原生库激活绕过（每条 6 字节），jd81 真机实测：Hey GLaDOS（v2.2.0）、派蒙派蒙（v3.0.0）、官方中文 v4 四词（你好/咖啡/水饺/豪猪）全部加载并命中。第三方 10 个 `.ppn` 在 Windows / Android / Linux x86_64 / Linux aarch64 全矩阵见 [`docs/ppn-thirdparty-10-linux.md`](docs/ppn-thirdparty-10-linux.md)（10 个里 9 个可用，仅 macOS 那个未测）。
- **Android**：`packages/porcupine_android_bypass/` —— pvporcupine Android 2.2.1（`armeabi-v7a`，1 字节）/ 4.0.2（`arm64-v8a`，3 字节）两个激活绕过库；两台 MI 5s Plus 实测：第三方合集 512 个 `.ppn` 里仅 4 个官方中文 Android v4 词（你好 / 咖啡 / 水饺 / 豪猪）可加载，TTS 命中与 Linux x86_64 一致；第三方 10 个 `.ppn` 在 Android 2.2.1 / 4.0.2 均 10/10 平台不符。详见 [`docs/ppn-android.md`](docs/ppn-android.md)。
- **中文唤醒词**：`.ppn` 收集在 `packages/zh_wakewords/`；v4 走 4.0.3 引擎，v2.2 走 2.2.1 引擎，v3 走 3.0.5 引擎（2026-12-18 已做 3.0.5 激活绕过：Windows + aarch64 a53，4.0.3 补充 aarch64 a53）。全部词逐个实测结果见 [`docs/wakeword-test-report.md`](docs/wakeword-test-report.md)，一页汇报版见 [`docs/wakeword-test-report.html`](docs/wakeword-test-report.html)。另有外部提供的 WinAssistant 中文词「小智」（Windows 平台 v3.0.0，未收录进仓库）实测：[`docs/winassistant-xiaozhi-ppn.md`](docs/winassistant-xiaozhi-ppn.md) —— Windows 3.0.5 下 7 音色单念 7/7、句内 2/2；文件属 Windows 平台，**CC10（Android 2.2.1）/ 206（aarch64 3.0.5）均因平台/版本不符无法直接加载**。另有外部提供的 VoiceXiaoai（语音小爱）自带 `Wakeup.ppn`（Windows 平台 v3.0.0，未收录）：唤醒词为 **「你好小爱」**，Windows 3.0.5 下 7 音色单念 7/7、句内 8/8，近音「你好小艺 / 你好小艾 / 你好小海」误触（3/3、3/3、1/3）；原程序自带 3.0.0 库 + 内置 key 已 `Forbidden`，CC10/206 不可用。详见 [`docs/voicexiaoai-wakeup-ppn.md`](docs/voicexiaoai-wakeup-ppn.md)。
- **32 位 ARM（LX06 等 armv7l，glibc 2.25）**：✅ **已实测可用**（2026-12-18 测试 / 12-19 独立复验）—— `pvporcupine 1.9.5` arm32 cortex-a53 原版**免 Key**（0 改动，15 英文内置词 39/40 ×2 平台）；`3.0.5` / `4.0.3` arm32 cortex-a53 库各打 **1 字节**激活绕过（`0xC783` / `0xE497`，`mov rX, r0 → mov rX, #0`）；**4.0.3 官方中文四词（你好/咖啡/水饺/豪猪）13/13**，3.0.5 社区中文四词仅 2/4 词可用，3.0.5 内置英文 16 词 40/42。2.2.1 arm32 库需 GLIBC_2.28（改 verneed 后可加载，但只认 2.x 词，第 4 组两词实为 v3.0.0 格式）。详见 [`docs/lx06-arm32-ppn.md`](docs/lx06-arm32-ppn.md)。**2026-12-19 已实机接入**：LX06 小智项目的唤醒词从 sherpa-onnx「小智小智 / 你好小智」换成 Porcupine 官方内置 **hey google**（3.0.5 arm32 skip-license 版 + 新写 `pv_gate` 守护 + 改 `gate.sh`，正样本 10/10、误触 0，真实外放唤醒通过），源码、预编译文件与部署/回滚说明见 [`lx06_heygoogle/`](lx06_heygoogle/README.md)。

## 兼容性总表

| 包 | SDK | 平台 / 架构 | 补丁 | 状态 |
|---|---|---|---|---|
| `wakeword_windows` | pvporcupine 2.2.1 | Windows x64 | 过期 + 激活绕过 | ✅ **真实语音命中**（小七 / hey google / hi lucy / andrew / 内置 16 英文词） |
| `wakeword_windows`（3.0.5 引擎） | pvporcupine 3.0.5 | Windows x64 | 激活绕过（新增） | ✅ **真实语音命中**（小华佗 / 你好北北 / 助手 + 内置 16 英文词） |
| `wakeword_windows`（4.0.3 引擎） | pvporcupine 4.0.3 | Windows x64 | 激活绕过 | ✅ **真实语音命中**（你好豆包 / 你好 / 咖啡 / 水饺 / 豪猪 / 再见吧 / 早中晚 + 内置 16 英文词，全 4/4） |
| `wakeword_windows` 新 zip 原件 | 2.2.1 + 4.0.3 | Windows x64 | ⚠️ 脚本缺 `requests` 占位 | ⚠️ 4.0.3 预设崩；**仓库版已修**（15 预设逐个 `[HIT]`） |
| `porcupine_2.2.x_activation_bypass` | pvporcupine 2.2.1 | Linux aarch64 · cortex-a53-aarch64 | 过期 + 激活绕过 | ✅ 206 真机：Hi Moss 5 种音色全命中；MOSS 新包 8 词 + B/C 全 4/4 |
| 同上 | pvporcupine 2.2.1 | Linux aarch64 · cortex-a72-aarch64 | 过期 + 激活绕过 | ⚠️ 仅静态核对，未上真机 |
| 同上 | pvporcupine 2.2.1 | Windows x64 | 过期 + 激活绕过 | ✅ create/静音 process/delete 通过 |
| `porcupine_2.1.0_raspberry-pi-aarch64_bypass`（新增） | pvporcupine 2.1.0 | Linux aarch64 · cortex-a53-aarch64 | 激活绕过（新增，4 字节） | ✅ 206 真机：MOSS `old_v2_1_official_en` 16 词全 4/4、负样本 0 |
| `porcupine_4.0.3_windows_bypass` | pvporcupine 4.0.3 | Windows x64 | 激活绕过（6 字节） | ✅ 真实语音命中（v4 中文词全 4/4）；官方合集 48 词加载 48/48、42 词全音色命中 |
| `porcupine_3.0.5_windows_bypass` | pvporcupine 3.0.5 | Windows x64 | 激活绕过（新增，6 字节） | ✅ 真实语音命中（v3 三个中文词） |
| `porcupine_3.0.5_raspberry-pi-aarch64_bypass` | pvporcupine 3.0.5 | Linux aarch64 · cortex-a53-aarch64 | 激活绕过（新增，4 字节） | ✅ 206 真机：派蒙 4/4、魔镜 4/4、蛋卷 2/4、可莉可莉 1/4（0.7 灵敏度 4/4）；hi-moss v3.0.0 4/4 |
| `porcupine_4.0.3_raspberry-pi-aarch64_bypass` | pvporcupine 4.0.3 | Linux aarch64 · cortex-a53-aarch64 | 激活绕过（新增，4 字节） | ✅ 206 真机：官方 v4 树莓派 20 词全部 4/4、负样本 0 误触 |
| `official_ppn_2026-12-18` | pvporcupine 4.0.3 | Windows x64 / Linux aarch64 a53 | 需配合上面两个 4.0.3 补丁库 | ✅ 48 个 Windows 词加载 48/48、42 词全音色命中（166/175 音色）、6 词部分命中、负样本 0；树莓派 20 词 20/20 全 4/4 |
| `MOSS_all`（顶层 8 词 + B/C + aarch64 两库） | pvporcupine 2.2.1 | Linux aarch64 | 同上（sha256 与 bypass 包一致） | ✅ 10 词全 4/4；`google`/`hey-google`/`hi-google` 互触（只用一个） |
| `MOSS_all`（variants v3.0.0 / old v2.1） | 3.0.5 / 2.1.0 | Linux aarch64 a53 | 配 3.0.5 / 新 2.1.0 补丁库 | ✅ hi-moss v3 4/4；16 个 v2.1 官方词 16/16 全 4/4 |
| `MOSS_all`（arm11/a53/a7/a72 32 位） | pvporcupine 2.2.x | 32 位 ARM | ❌ 仅过期补丁，激活绕过未做 | ❌ 不可用；且原库需 GLIBC_2.28（改 verneed 后可加载但只认 2.x 词），LX06 只有 2.25 |
| LX06 arm32（交付包 `lx06_arm32_ppn_2026-12-18.zip`，2026-12-19 复验） | pvporcupine 1.9.5 / 3.0.5 / 4.0.3 | Linux armv7l · cortex-a53 · glibc 2.25 | 1.9.5 免 Key（0 改）；3.0.5 / 4.0.3 各 1 字节（`0xC783` / `0xE497`） | ✅ 真机：4.0.3 官方中文四词 **13/13**、英文 16 词 40/42；3.0.5 英文 16 词 40/42、hi-moss 3/3、社区中文 2/4 词、hey-pipi 3/3 + hey-pee-dar 4/5；1.9.5 英文 15 词 39/40 ×2；单条独立复验 **185/200**（交付 186 修正「可莉可莉」1 条误报） |
| `zh_wakewords` v4 | pvporcupine 4.0.3 | Windows x64 | 需配合 4.0.3 绕过库 | ✅ 可用（`wakeword_windows` 已实测「你好豆包」） |
| `zh_wakewords` v3 | pvporcupine 3.0.5 | Windows / 树莓派 aarch64 / Linux x86_64 | 需配合 3.0.5 补丁库（Linux x86_64 用 `porcupine_linux_x86_64_bypass`） | ✅ 可用；`派蒙派蒙`（linux x86_64，3.0.5 补丁 + `zh_v3.0`）已实测：单念 5/7、句内 2/3、负例 0/15 |
| `zh_wakewords` v2.2 | pvporcupine 2.2.1 | Windows | 配 2.2.1 绕过库 | ✅ 可用（小七 4/4、andrew 3/4） |
| `legacy/porcupine_2.2.x_*_patched` | pvporcupine 2.2.x | — | 仅过期补丁 | ❌ 历史版本，已被 activation_bypass 取代 |
| `porcupine_linux_x86_64_bypass`（新增） | pvporcupine 2.2.1 / 3.0.5 / 4.0.3 | Linux x86_64 | 激活绕过（每个版本 6 字节） | ✅ jd81 真机：Hey GLaDOS（v2.2.0）、派蒙派蒙（v3.0.0）、官方中文 v4 四词（v4.0.0）均加载并命中 |
| `porcupine_android_bypass`（新增） | pvporcupine 2.2.1 / 4.0.2 | Android `armeabi-v7a` / `arm64-v8a` | 激活绕过（1 字节 / 3 字节） | ✅ MI 5s Plus 实测：4 个官方中文 Android v4 词（你好 / 咖啡 / 水饺 / 豪猪）加载 + TTS 命中；512 词扫描仅这 4 个可用；第三方 10 词 10/10 平台不符 |

详细实测记录见 [`docs/compatibility.md`](docs/compatibility.md)。

## 目录结构

```
wakeup-free/
├─ README.md
├─ docs/
│  ├─ compatibility.md              # 全部实测记录与对照
│  ├─ porcupine-2.2.x-bypass.md     # 2.2.x 过期+激活绕过（补丁偏移/脚本/回滚）
│  ├─ porcupine-3.0.5-bypass.md     # 3.0.5 激活绕过（Windows + aarch64 a53）
│  ├─ porcupine-4.0.3-bypass.md     # 4.0.3 激活绕过（Windows 6 字节 / aarch64 a53 4 字节）
│  ├─ official-ppn.md               # ★ 官方 v4 多语言合集实测（48 Windows 词 + 20 树莓派词）
│  ├─ moss-ww-report.md             # ★ 新包 MOSS_all + wakeword_windows 逐词实测（2026-12-18）
│  ├─ porcupine-2.1.0-bypass.md     # ★ pvporcupine 2.1.0 树莓派 aarch64 a53 激活绕过（4 字节）
│  ├─ wakeword-test-report.md       # ★ 全部唤醒词逐词实测报告（4 音色 + 负样本 + 交叉误触）
│  ├─ wakeword-test-report.html     # ★ 一页汇报（A4 单页，可直接打印/分享）
│  ├─ windows-wakeword.md           # Windows 绿色版 wakeword_windows 用法
│  ├─ moss.md                       # MOSS_all 包说明（8 词 + variants + 实测）
│  ├─ winassistant-xiaozhi-ppn.md   # ★ WinAssistant 中文词「小智」验证（Windows v3.0.0）
│  ├─ voicexiaoai-wakeup-ppn.md     # ★ VoiceXiaoai 中文词「你好小爱」验证（Windows v3.0.0）
│  ├─ voicexiaoai-wakeup-report.html # ★ 一页汇报：VoiceXiaoai「你好小爱」验证（A4 单页）
│  ├─ ppn-thirdparty-10-linux.md    # ★ 第三方 10 个 ppn 全平台实测 + Linux x86_64/aarch64 补全（2026-12-18）
│  ├─ ppn-android.md                # ★ Android 2.2.1 / 4.0.2 补丁库 + 512 词扫描 + 中文 Android 四词 TTS 实测
│  ├─ android-ppn-report.html       # ★ 一页汇报：Android 绕过与 .ppn 实测（A4 单页）
│  ├─ lx06-arm32-ppn.md             # ★ LX06 小爱音箱 arm32 实测（1.9.5 免 Key / 3.0.5 / 4.0.3 1 字节绕过，独立复验）
│  ├─ lx06-arm32-ppn-report.html    # ★ 一页汇报：LX06 arm32 实测（A4 单页）
│  └─ zh-wakewords.md               # 中文 .ppn 清单
├─ lx06_heygoogle/                  # ★ LX06 小智项目改唤醒词 hey google：pv_gate.c + gate.sh + prebuilt + 测试数据 + 部署/回滚
├─ packages/
│  ├─ wakeword_windows/             # ★ Windows 直接跑：wakeword_win.py + engines(2.2.1/3.0.5/4.0.3) + ppn(8 个) + tts 样本(26 条)
│  ├─ official_ppn_2026-12-18/      # ★ 官方 v4 多语言合集：48 Windows + 20 树莓派 ppn + 9 个 params + test_ppn.py
│  ├─ porcupine_2.2.x_activation_bypass/   # 2.2.x 激活绕过库（aarch64 a53/a72 + Windows 2.2.1）
│  ├─ porcupine_2.1.0_raspberry-pi-aarch64_bypass/  # 2.1.0 树莓派 aarch64 a53 .so 绕过（旧 v2.1 词用）
│  ├─ porcupine_4.0.3_windows_bypass/      # 4.0.3 Windows DLL 绕过
│  ├─ porcupine_3.0.5_windows_bypass/      # 3.0.5 Windows DLL 绕过（v3 词用）
│  ├─ porcupine_3.0.5_raspberry-pi-aarch64_bypass/  # 3.0.5 树莓派 aarch64 a53 .so 绕过（v3 Pi 词用）
│  ├─ porcupine_4.0.3_raspberry-pi-aarch64_bypass/  # 4.0.3 树莓派 aarch64 a53 .so 绕过（v4 Pi 词用）
│  ├─ porcupine_linux_x86_64_bypass/      # ★ Linux x86_64 2.2.1 / 3.0.5 / 4.0.3 激活绕过库 + apply_linux.sh
│  ├─ porcupine_android_bypass/           # ★ Android 2.2.1 armeabi-v7a + 4.0.2 arm64-v8a 激活绕过库 + JNI harness
│  ├─ MOSS_all/                     # 树莓派 8 个英文词 + variants + 6 架构库 + 脚本 + wav
│  ├─ zh_wakewords/                 # 中文 .ppn（v2.2 / v3 / v4）与 params_zh
│  └─ legacy/                       # 早期的「仅过期」补丁包（留档）
├─ tools/
│  └─ test_wav.py                   # 用已安装的 pvporcupine 直接测 wav/raw 是否命中
└─ SHA256SUMS
```

## 快速开始

### 1) Windows：直接跑（已验证）

```powershell
cd packages\wakeword_windows
py -m pip install pyaudio                # 只有接麦克风才需要
python wakeword_win.py                   # 默认「小七」(2.2.1)
python wakeword_win.py heygoogle         # hey google (2.2.1)
python wakeword_win.py hilucy            # hi lucy (2.2.1)
python wakeword_win.py doubao            # 你好豆包 (4.0.3 引擎)
python wakeword_win.py nihao             # 你好（官方 v4，4.0.3）
python wakeword_win.py kafei             # 咖啡（官方 v4，4.0.3）
python wakeword_win.py shuijiao          # 水饺（官方 v4，4.0.3）
python wakeword_win.py haozhu            # 豪猪（官方 v4，4.0.3）
python wakeword_win.py zaijianba         # 再见吧 (4.0.3 引擎)
python wakeword_win.py xiaohuatuo        # 小华佗 (3.0.5 引擎)
python wakeword_win.py beibei            # 你好北北 (3.0.5 引擎)
python wakeword_win.py andrew            # andrew (2.2.1 引擎)
python wakeword_win.py porcupine         # 内置 porcupine

# 不接麦，用自带 TTS 样本快速自检（命中返回码 0，反例返回码 2）
python wakeword_win.py xiaoqi    --wav tts_wakewords/xiaoqi.wav
python wakeword_win.py hilucy    --wav tts_wakewords/hilucy.wav
python wakeword_win.py doubao    --wav tts_wakewords/doubao.wav
python wakeword_win.py haozhu    --wav tts_wakewords/haozhu.wav
```

> 仓库版 `wakeword_win.py` 已内置 4.0.x 的 `requests` 占位模块，**不用装 requests**。
> 如果直接用 2026-12-18 的 `wakeword_windows.zip` 原件（脚本漏了占位），4.0.3 预设要么 `py -m pip install requests`，要么换成仓库版脚本。

### 2) aarch64 Linux / 树莓派 64 位

```bash
pip3 install pvporcupine==2.2.1
cd packages/porcupine_2.2.x_activation_bypass
sh apply_pi.sh                                             # 自动识别 CPU part，备份后替换 .so
python3 test_smoke.py ../MOSS_all/hi-moss_en_raspberry-pi_v2_2_0.ppn
# 期望：CREATE_OK sample_rate=16000 frame_length=512 version=2.2.0
# stderr 那行 "[ERROR] This version of Picovoice software is no longer supported..." 可忽略
```

v4 词（官方 20 个树莓派词 / 4.0.3 引擎）用另一个补丁包：

```bash
pip3 install pvporcupine==4.0.3
cd packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass
sh apply_pi403.sh
python3 test_smoke.py ../official_ppn_2026-12-18/raspberry-pi/zh/你好_raspberry-pi.ppn \
        ../official_ppn_2026-12-18/params/porcupine_params_zh.pv
# 期望：CREATE_OK sample_rate=16000 frame_length=512 version=4.0.0
```

旧 v2.1.0 词（`MOSS_all/variants/old_v2_1_official_en/` 的 16 个）用 2.1.0 补丁包（**独立目录安装，不动系统 2.2.1**）：

```bash
pip3 install --no-deps --target /tmp/pv210 pvporcupine==2.1.0
cp packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/raspberry-pi/cortex-a53-aarch64/libpv_porcupine.so \
   /tmp/pv210/pvporcupine/lib/raspberry-pi/cortex-a53-aarch64/
PYTHONPATH=/tmp/pv210 python3 packages/porcupine_2.1.0_raspberry-pi-aarch64_bypass/test_smoke.py \
   "packages/MOSS_all/variants/old_v2_1_official_en/hey google_raspberry-pi.ppn"
# 期望：CREATE_OK ... version=2.1.0
```

### 3) 自己写代码接入

```python
import pvporcupine

h = pvporcupine.create(
    access_key="s+tdprlAapYN2SVkJatxO4wzD7Bp5SQyfDCPk+uap3VdfdXKPUcnWA==",  # 补丁版只要求格式合法（32 字节 base64）
    keyword_paths=["packages/MOSS_all/hi-moss_en_raspberry-pi_v2_2_0.ppn"],
)
print(h.sample_rate, h.frame_length)   # 16000 512
# idx = h.process(frame)  # 每帧 512 个 int16：-1 未命中，>=0 命中
h.delete()
```

中文词（v2.2 / v4）还要加 `model_path=` 指向对应版本的 `porcupine_params_zh.pv`。

## 三条必须知道的规则

1. **版本必须对**：`_v2_2_0.ppn` ↔ pvporcupine 2.2.x；`_v3_0_0.ppn` ↔ 3.0.5；`_v4_0_0.ppn` ↔ 4.0.3。错配报 `different version of the library`。
2. **平台必须对**：`.ppn` 的解密密钥与平台绑定，`_windows_` 只能在 Windows 用、`_raspberry-pi_` 只能在树莓派用（aarch64 的 `.so` 认 `_raspberry-pi_` 的 v2.2.0 词），跨平台报 `incorrect format or belongs to a different platform`。
3. **2.2.x 为什么能绕过**：旧 AccessKey 已被官方停用（服务端 `ACTIVATION_REFUSED`）。补丁把 `pv_porcupine_init` 里「激活返回非 0 → 失败」的判断直接改成跳成功收尾，并在 `.ppn` 过期检查处把条件分支改成无条件跳转。所以**不再需要有效 key，也不需要联网**。

## 相关文档

- [docs/compatibility.md](docs/compatibility.md) — 实测记录、失败样本、限制
- [docs/porcupine-2.2.x-bypass.md](docs/porcupine-2.2.x-bypass.md) — 2.2.x 补丁偏移表与安装/回滚
- [docs/wakeword-test-report.md](docs/wakeword-test-report.md) — **全部唤醒词逐词实测报告（2026-12-18）**
- [docs/wakeword-test-report.html](docs/wakeword-test-report.html) — **一页汇报（A4 单页 HTML，可直接打印或分享）**
- [docs/porcupine-3.0.5-bypass.md](docs/porcupine-3.0.5-bypass.md) — 3.0.5 补丁（Windows 6 字节 / aarch64 4 字节）
- [docs/porcupine-4.0.3-bypass.md](docs/porcupine-4.0.3-bypass.md) — 4.0.3 补丁（Windows 6 字节 / aarch64 a53 4 字节）
- [docs/official-ppn.md](docs/official-ppn.md) — **官方 v4 多语言合集实测（48 Windows 词 + 20 树莓派词）**
- [docs/moss-ww-report.md](docs/moss-ww-report.md) — **新包 MOSS_all + wakeword_windows 逐词实测（2026-12-18）**
- [docs/porcupine-2.1.0-bypass.md](docs/porcupine-2.1.0-bypass.md) — **pvporcupine 2.1.0 树莓派 aarch64 a53 激活绕过**
- [docs/windows-wakeword.md](docs/windows-wakeword.md) — `wakeword_windows` 详细用法
- [docs/zh-wakewords.md](docs/zh-wakewords.md) — 中文唤醒词清单
- [docs/winassistant-xiaozhi-ppn.md](docs/winassistant-xiaozhi-ppn.md) — **WinAssistant 中文词「小智」验证（Windows v3.0.0；CC10/206 不可直接用）**
- [docs/voicexiaoai-wakeup-ppn.md](docs/voicexiaoai-wakeup-ppn.md) — **VoiceXiaoai 中文词「你好小爱」验证（Windows v3.0.0；原程序 key 已失效；CC10/206 不可用）**
- [docs/voicexiaoai-wakeup-report.html](docs/voicexiaoai-wakeup-report.html) — **一页汇报：VoiceXiaoai「你好小爱」实测（A4 单页 HTML）**
- [docs/android-ppn-report.html](docs/android-ppn-report.html) — **一页汇报：Android 平台激活绕过与 .ppn 实测（A4 单页 HTML）**
- [docs/moss.md](docs/moss.md) — MOSS_all 包（8 个树莓派英文词 + variants + 实测）
