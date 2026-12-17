# 官方 v4 唤醒词合集（.ppn）· 2026-12-18

> 来源：GitHub 官方仓库 `Picovoice/porcupine`（master 分支，2026-12-18 抓取）。
> 全部是 **v4.0.0** 格式，用 **4.0.3 引擎**（`../wakeword_windows/engines/4.0.3` 即可）。
> 2.2.1 引擎加载会报格式错，属正常。
> 完整实测记录（48 词 × 音色矩阵、6 个部分命中词、0.7 复测、树莓派 20 词）见 [`docs/official-ppn.md`](../../docs/official-ppn.md)。

## 目录与数量

| 目录 | 数量 | 唤醒词 | 实测（灵敏度 0.5） |
|---|---|---|---|
| `windows/en/` | 16 | alexa、americano、blueberry、bumblebee、computer、grapefruit、grasshopper、hey barista、hey google、hey siri、jarvis、ok google、pico clock、picovoice、porcupine、terminator | 16/16 全音色命中（4/4） |
| `windows/zh/` | 4 | 你好、咖啡、水饺、豪猪 | 4/4 全音色命中 |
| `windows/de/` | 5 | ananas、heuschrecke、himbeere、leguan、stachelschwein | 4 全中；himbeere 3/4（缺 Jonas） |
| `windows/es/` | 4 | emparedado、leopardo、manzana、murciélago | 4/4 全音色命中 |
| `windows/fr/` | 5 | framboise、mon chouchou、parapluie、perroquet、tournesol | 4 全中；mon chouchou 3/4（缺 Sylvie） |
| `windows/it/` | 4 | cameriere、espresso、porcospino、silenzio bruno | 2/2 全音色命中 |
| `windows/ja/` | 3 | りんご、忍者、武士 | 忍者 / 武士 2/2；りんご 1/2（仅 Nanami） |
| `windows/ko/` | 3 | 빅스비、아이스크림、코뿔소 | 빅스비 / 아이스크림 3/3；코뿔소 2/3（缺 InJoon） |
| `windows/pt/` | 4 | abacaxi、fenômeno、formiga、porco-espinho | formiga / porco-espinho 4/4；abacaxi 2/4；fenômeno 1/4（0.7 → 2/4） |
| **windows 合计** | **48** | 全部 v4.0.0，48/48 加载成功 | 42 词全中，负样本 0 误触 |
| `raspberry-pi/en/` + `raspberry-pi/zh/` | 20 | 树莓派版（en 16 + zh 4，与 windows 同名） | 配 4.0.3 aarch64 a53 补丁库：**20/20 全部 4/4**，负样本 0 |
| `params/` | 9 | `porcupine_params[_de\|_es\|_fr\|_it\|_ja\|_ko\|_pt\|_zh].pv` | 按语言传给 `model_path=` |

## 用哪个参数文件

`en` 用 `porcupine_params.pv`（也是引擎内置默认）；`zh` 用 `porcupine_params_zh.pv`；其余按语言对应（de / es / fr / it / ja / ko / pt）。
中文词必须带 `porcupine_params_zh.pv`，否则报错。

## 自检

```powershell
# 在本目录下（默认去 ../wakeword_windows/engines/4.0.3 找引擎，不需要 pip 装 pvporcupine）
python test_ppn.py
python test_ppn.py --wav        # 顺带跑 tts_wakewords 里 15 条 TTS wav
```

`test_ppn.py` 在缺少 `requests` 时会自动塞一个最小占位模块（4.0.x 的 `pvporcupine` import 时需要，只用于在线激活，补丁版不会真的联网）。

自带的 `tts_wakewords/` 是早期 15 条实测样本：咖啡 / 水饺 / 豪猪 / 你好（慢速、重复）听起来都 HIT；
「你好」正常语速单念容易 MISS（TTS 说得太快太短，换慢速或重复即可命中）。

## 树莓派（aarch64）跑这 20 个词

此前只有 2.2.1 的树莓派补丁引擎，跑不了这些 v4 词。**2026-12-18 已补上 4.0.3 的 aarch64 a53 激活绕过**：

```bash
pip3 install pvporcupine==4.0.3
cd packages/porcupine_4.0.3_raspberry-pi-aarch64_bypass
sh apply_pi403.sh
python3 test_smoke.py ../official_ppn_2026-12-18/raspberry-pi/en/jarvis_raspberry-pi.ppn
```

`raspberry-pi/*` 只能树莓派 / aarch64 库加载，`windows/*` 只能 Windows 库加载，跨平台报 `incorrect format or belongs to a different platform`。

## 关于「小爱同学 / 天猫精灵 / 你好小智」

这三个**不是** Picovoice 官方唤醒词，公开渠道也没有 `.ppn`（已查 GitHub 仓库/代码搜索、Gitee、HuggingFace、Bing/360，均无结果）。
自定义唤醒词在 Picovoice Console 用账号单独训练，默认只给本人。三条路：

1. **自己训**：Picovoice Console（免费账号）→ Porcupine → 新建中文关键词 → 选 Windows / Raspberry Pi 平台 → 下载 `.ppn`（中文同时下 `porcupine_params_zh.pv`）。训出来是 v4.0.0 格式，可直接配本仓库 4.0.3 引擎。
2. **用现成的近似词**：官方中文 4 个（你好 / 咖啡 / 水饺 / 豪猪）+ 本仓库收集的社区词（小七、你好豆包、小华佗、助手、你好北北、可莉可莉、派蒙、蛋卷、魔镜、再见吧、早中晚…）。
3. **换引擎 / 格式**：ESP-SR（小智硬件）、sherpa-onnx、openWakeWord 等离线中文 KWS，那就不叫 `.ppn` 了。

## 老的「梦」：官方 2.2.1 英文 16 词

`wakeword_windows/engines/2.2.1/.../resources/keyword_files/windows` 里也有同一批英文 16 词，可直接用 2.2.1 引擎（不需要本目录的 v4 文件）。
