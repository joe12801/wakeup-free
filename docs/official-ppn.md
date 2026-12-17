# 官方 v4 唤醒词合集实测（2026-12-18）

对应包：`packages/official_ppn_2026-12-18/`（来源：GitHub 官方仓库 `Picovoice/porcupine` master，2026-12-18 抓取）
配套补丁：`packages/porcupine_4.0.3_windows_bypass/`（Windows）、`packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass/`（aarch64 a53，本轮新增）

> 结论：**48 个 Windows 官方词全部能被 4.0.3 引擎加载（48/48），42 个在默认灵敏度 0.5 下 4 个音色全中，6 个部分命中**（pt/fenômeno 把灵敏度提到 0.7 由 1/4 → 2/4，其余 5 个不变）；**20 个树莓派官方词在 206 真机上全部 4/4 命中**；所有词负样本 **0 误触**。
> 所有结果都是 TTS 合成语音，不是真人。

## 一、环境与方法

| 项目 | 内容 |
|---|---|
| Windows 引擎 | 本机，`packages/wakeword_windows/engines/4.0.3`（补丁 DLL，见 `porcupine_4.0.3_windows_bypass`），调用 `create(access_key=KEY, keyword_paths=[ppn], model_path=params/…)` |
| aarch64 引擎 | `192.168.2.206`（Armbian，aarch64，CPU part `0xd03` → cortex-a53-aarch64），pip 安装 pvporcupine 4.0.3 + 本仓库补丁 `.so` |
| 音频 | edge-tts 合成，9 种语言各自 2–4 种音色（见下表）；ffmpeg 转 16 kHz 单声道 s16，`adelay=300ms`（前导静音）+ `apad=0.7s`（尾部补静音） |
| 判定 | 按 `frame_length=512`（32ms/帧）喂 `handle.process()`，任意帧 `>=0` 记为命中；默认灵敏度 **0.5**；0.5 下有音色未命中或未全中时，补测 **0.7** |
| 负样本 | 每种语言 1 条普通句子（用该语言第 1 个音色合成），每个词**先喂负样本再喂各音色**，负样本期间命中即记误触 |
| 词表 | Windows 48 词 = en 16 + zh 4 + de 5 + es 4 + fr 5 + it 4 + ja 3 + ko 3 + pt 4；树莓派 20 词 = en 16 + zh 4（与 Windows 同名同语言） |

### 音色与负样本

| 语言 | 音色（edge-tts） | 负样本句子 |
|---|---|---|
| en | en-US-Aria / Jenny / Guy / Christopher | Hello there, how are you doing today? The weather is nice. |
| zh | zh-CN-Xiaoxiao / Xiaoyi / Yunxi / Yunyang | 今天天气不错，我们出去走走吧。 |
| de | de-DE-Tanja / Christoph，de-AT-Ingrid / Jonas | Guten Morgen, wie geht es Ihnen heute? Das Wetter ist schön. |
| es | es-ES-Elvira / Alvaro，es-MX-Dalia / Jorge | Hola, ¿cómo estás hoy? Hace muy buen tiempo. |
| fr | fr-FR-Yvette / Yves，fr-CA-Sylvie / Antoine | Bonjour, comment allez-vous aujourd'hui ? Il fait très beau. |
| it | it-IT-Isabella / Diego | Ciao, come stai oggi? Il tempo è molto bello. |
| ja | ja-JP-Nanami / Keita | こんにちは、今日はいい天気ですね。 |
| ko | ko-KR-SunHi / InJoon / HyunsuMultilingual | 안녕하세요, 오늘 날씨가 정말 좋네요. |
| pt | pt-BR-Francisca / Antonio，pt-PT-Raquel / Duarte | Olá, como você está hoje? O tempo está muito bonito. |

> 意大利语只有 2 个音色、日语 2 个、韩语 3 个（该语言可选音色本就少）；其余均为 4 个。所以「全中」是按该语言实际音色数计算的（4/4、2/2、3/3 都算全中）。

## 二、Windows 48 词（灵敏度 0.5）

统计：加载 **48/48**，全音色命中 **42/48**，总命中音色 **166/175（94.9%）**，负样本误触 **0**。
首次命中时间（含 300ms 前导静音）**1.09–1.75s**。

### 中文（4/4 全中）

| 唤醒词 | 命中 | 首次命中(s) | 备注 |
|---|---|---|---|
| 你好 | 4/4 | 1.16–1.29 | Xiaoxiao / Xiaoyi / Yunxi / Yunyang |
| 咖啡 | 4/4 | 1.09–1.25 | |
| 水饺 | 4/4 | 1.29–1.43 | |
| 豪猪 | 4/4 | 1.10–1.29 | |

### 英文（16/16 全中，各 4/4）

| 唤醒词 | 命中 | 首次命中(s) | 唤醒词 | 命中 | 首次命中(s) |
|---|---|---|---|---|---|
| alexa | 4/4 | 1.23–1.31 | ok google | 4/4 | 1.48–1.59 |
| americano | 4/4 | 1.44–1.50 | pico clock | 4/4 | 1.45–1.56 |
| blueberry | 4/4 | 1.22–1.32 | picovoice | 4/4 | 1.28–1.44 |
| bumblebee | 4/4 | 1.17–1.26 | porcupine | 4/4 | 1.32–1.46 |
| computer | 4/4 | 1.18–1.34 | terminator | 4/4 | 1.26–1.35 |
| grapefruit | 4/4 | 1.27–1.36 | hey barista | 4/4 | 1.46–1.53 |
| grasshopper | 4/4 | 1.27–1.37 | hey google | 4/4 | 1.32–1.42 |
| jarvis | 4/4 | 1.22–1.28 | hey siri | 4/4 | 1.33–1.39 |

### 德语（5 词，19/20 音色）

| 唤醒词 | 命中 | 首次命中(s) | 备注 |
|---|---|---|---|
| ananas | 4/4 | 1.19–1.34 | |
| heuschrecke | 4/4 | 1.26–1.43 | |
| himbeere | **3/4** | 1.28–1.40 | 缺 Jonas（de-AT 男声）；0.7 仍 3/4 |
| leguan | 4/4 | 1.18–1.30 | |
| stachelschwein | 4/4 | 1.38–1.53 | |

### 西班牙语（4 词，16/16 音色）

| 唤醒词 | 命中 | 首次命中(s) | 备注 |
|---|---|---|---|
| emparedado | 4/4 | 1.40–1.54 | |
| leopardo | 4/4 | 1.34–1.40 | |
| manzana | 4/4 | 1.29–1.38 | |
| murciélago | 4/4 | 1.39–1.49 | |

### 法语（5 词，19/20 音色）

| 唤醒词 | 命中 | 首次命中(s) | 备注 |
|---|---|---|---|
| framboise | 4/4 | 1.32–1.40 | |
| mon chouchou | **3/4** | 1.34–1.45 | 缺 Sylvie（fr-CA 女声）；0.7 仍 3/4 |
| parapluie | 4/4 | 1.22–1.40 | |
| perroquet | 4/4 | 1.27–1.30 | |
| tournesol | 4/4 | 1.31–1.38 | |

### 意大利语（4 词，8/8 音色）

| 唤醒词 | 命中 | 首次命中(s) | 备注 |
|---|---|---|---|
| cameriere | 2/2 | 1.42–1.46 | |
| espresso | 2/2 | 1.46–1.48 | |
| porcospino | 2/2 | 1.53–1.54 | |
| silenzio bruno | 2/2 | 1.74–1.75 | 三个音节，命中偏晚 |

### 日语（3 词，5/6 音色）

| 唤醒词 | 命中 | 首次命中(s) | 备注 |
|---|---|---|---|
| りんご | **1/2** | 1.30 | 仅 Nanami；0.7 仍 1/2 |
| 忍者 | 2/2 | 1.18–1.33 | |
| 武士 | 2/2 | 1.14–1.23 | |

### 韩语（3 词，8/9 音色）

| 唤醒词 | 命中 | 首次命中(s) | 备注 |
|---|---|---|---|
| 빅스비 | 3/3 | 1.27–1.41 | |
| 아이스크림 | 3/3 | 1.43–1.46 | |
| 코뿔소 | **2/3** | 1.29–1.31 | 缺 InJoon；0.7 仍 2/3 |

### 葡萄牙语（4 词，11/16 音色）

| 唤醒词 | 命中 | 首次命中(s) | 备注 |
|---|---|---|---|
| abacaxi | **2/4** | 1.40–1.47 | 仅 pt-BR（Francisca / Antonio）；0.7 仍 2/4 |
| fenômeno | **1/4** | 1.43 | 0.5 仅 Antonio；**0.7 提到 2/4**（+ Francisca） |
| formiga | 4/4 | 1.35–1.53 | |
| porco-espinho | 4/4 | 1.38–1.66 | |

> 葡萄牙语 4 个音色里 2 个是 pt-BR、2 个是 pt-PT；未命中的基本都是 pt-PT（Raquel / Duarte）或跨方言音色，推测是欧洲葡语与巴西葡语的发音差异（`fenômeno` 在 pt-PT 读开音/闭音元音不同），不是模型坏了。

## 三、部分命中 6 词与灵敏度 0.7 复测

| 语言 | 唤醒词 | 0.5 | 0.7 | 变化 |
|---|---|---|---|---|
| de | himbeere | 3/4（缺 Jonas） | 3/4 | 不变 |
| fr | mon chouchou | 3/4（缺 Sylvie） | 3/4 | 不变 |
| ja | りんご | 1/2（仅 Nanami） | 1/2 | 不变 |
| ko | 코뿔소 | 2/3（缺 InJoon） | 2/3 | 不变 |
| pt | abacaxi | 2/4（Francisca / Antonio） | 2/4 | 不变 |
| pt | fenômeno | 1/4（Antonio） | **2/4**（Francisca / Antonio） | ⬆ +1 |

0.7 下 6 个词负样本仍 0 误触。没有做「其他词交叉互听」（与前一轮中文词互测不同），但 48 个 Windows 词各自开头的本语言负样本均未误触。

## 四、树莓派 20 词（206 真机，4.0.3 aarch64 补丁，灵敏度 0.5）

统计：加载 **20/20**，**20/20 全部 4/4**，负样本 **0**，首次命中 **1.14–1.49s**（含 300ms 前导静音）。

| 语言 | 唤醒词 | 命中 | 首次命中(s) |
|---|---|---|---|
| en | alexa | 4/4 | 1.23–1.31 |
| en | americano | 4/4 | 1.44–1.50 |
| en | blueberry | 4/4 | 1.22–1.32 |
| en | bumblebee | 4/4 | 1.17–1.26 |
| en | computer | 4/4 | 1.18–1.34 |
| en | grapefruit | 4/4 | 1.27–1.36 |
| en | grasshopper | 4/4 | 1.27–1.37 |
| en | hey barista | 4/4 | 1.46–1.53 |
| en | hey google | 4/4 | 1.32–1.42 |
| en | hey siri | 4/4 | 1.33–1.39 |
| en | jarvis | 4/4 | 1.22–1.28 |
| en | ok google | 4/4 | 1.48–1.59 |
| en | pico clock | 4/4 | 1.45–1.56 |
| en | picovoice | 4/4 | 1.28–1.44 |
| en | porcupine | 4/4 | 1.32–1.46 |
| en | terminator | 4/4 | 1.26–1.35 |
| zh | 你好 | 4/4 | 1.16–1.29 |
| zh | 咖啡 | 4/4 | 1.09–1.25 |
| zh | 水饺 | 4/4 | 1.29–1.43 |
| zh | 豪猪 | 4/4 | 1.10–1.29 |

> 树莓派 20 词与 Windows 48 词中的同名英文/中文词，命中结果与耗时完全一致（同一批 wav，库不同平台，模型行为基本一致）。
> 第一次跑 20 个词时用的是打错位置的补丁库（改的是模型引擎初始化），全部 `LOAD-FAIL … 00000136`；改用正确补丁点 `0xf1dc` 后 20/20 通过 —— 过程记录见 `packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass/README_4.0.3_树莓派aarch64激活绕过.md`。

## 五、怎么复现

```powershell
# Windows：只需加载（约 2.5s/词，48 词约 2 分半）
cd packages\official_ppn_2026-12-18
python test_ppn.py
python test_ppn.py --wav        # 顺带跑自带 15 条 TTS wav（HIT/MISS 明细）
```

```bash
# 树莓派 / aarch64 a53：先装 4.0.3 + 打补丁
pip3 install pvporcupine==4.0.3
cd packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass
sh apply_pi403.sh
python3 test_smoke.py ../official_ppn_2026-12-18/raspberry-pi/zh/咖啡_raspberry-pi.ppn \
        ../official_ppn_2026-12-18/params/porcupine_params_zh.pv
```

> 注：`test_ppn.py` 只做「加载 + 自带 15 条 wav」；本文件里 48 词 × 音色的完整矩阵是用另一套多语言 TTS 脚本跑的（每词按本语言音色合成 wav → 逐帧喂 `process()`，再喂负样本判定误触），脚本未入库（体积主要是 184 个 wav）。

## 六、局限与注意

1. **仅 TTS 合成音**：未见真人、不同麦克风、远场/噪声下的表现；TTS 音色偏「标准播音」，实际误唤醒率未评估。
2. **引擎版本必须 4.0.3**：合集里全部 `.ppn` 都是 v4.0.0；2.2.1 引擎会报版本/格式错。
3. **平台绑定**：`windows/*` 只能 Windows x64 用，`raspberry-pi/*` 只能树莓派（aarch64）用，不能混。
4. **参数文件按语言**：`en` 用 `params/porcupine_params.pv`，其余 `params/porcupine_params_<lang>.pv`；中文必须传 `porcupine_params_zh.pv`。
5. **6 个部分命中词**：主要是音色/方言差异，换灵敏度也救不回来（只有 fenômeno 0.7 有改善）；如果实际场景需要，建议用目标场景的真人录音复测。
6. **「小爱同学 / 天猫精灵 / 你好小智」不在官方合集里**，官方仓库没有这三个词，需要自己在 Picovoice Console 训练（见包内 README 说明）。
7. aarch64 补丁只覆盖 `cortex-a53-aarch64`，`cortex-a72` / `cortex-a76` 未做。
