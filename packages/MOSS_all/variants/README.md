# variants 说明（不会被 wakeword_multi.py 自动加载）

这些是同一唤醒词的不同版本/不同次训练，或版本不兼容的旧文件。**默认不用**，留档备查。

## hi-moss v2.2 另两个 build（都能用）

| 文件 | 来源 | sha256 前 12 | 206 实测 |
|---|---|---|---|
| 顶层 `hi-moss_en_raspberry-pi_v2_2_0.ppn` | Orator-main / MOSS 包 | 901ffaf08ab1 | HIT |
| `hi-moss_en_raspberry-pi_v2_2_0.B.ppn` | `E:\桌面\desk\fsdownload\moss\` | 7d705ca2a833 | HIT（frame 28） |
| `hi-moss_en_raspberry-pi_v2_2_0.C-bak.ppn` | `E:\桌面\desk\fsdownload\wifi_chatgpt\hi-moss...-bak.ppn` | 4ac8e2842304 | HIT（frame 28） |

三个文件逐字节差异 2631+ / 2644 → 是三次独立下载的模型，不是改坏的文件。想换识别手感可以拿 B/C 替换顶层的 A（文件名要改回 `hi-moss_en_raspberry-pi_v2_2_0.ppn` 才会被 multi 脚本加载）。

## hi-moss v3.0.0（当前引擎跑不了）

`hi-moss_en_raspberry-pi_v3_0_0.ppn`（sha 0c9a95776b22，`C:\Users\Administrator\Desktop\fsdownload\WIFI2.0\`）
在 2.2.1 下实测报错：

```
[ERROR] keyword file belongs to a different version of the library. keyword file is `3.0.0` while the library is `2.2.0`.
```

要用它得装 **pvporcupine 3.0.5**（3.0.x 的库）并做对应的激活绕过（**未做**；aarch64 的 3.0.5 .so 还没打补丁）。要的话说一声。

## old_v2_1_official_en/（官方英文树莓派 v2.1.0，16 个）

来自 `C:\Users\Administrator\Desktop\fsdownload\WIFI2.0\myenv\Lib\site-packages\pvporcupine\resources\keyword_files\raspberry-pi\`
（那套 myenv 里装的是 pvporcupine 2.1.0，所以词也是 v2.1.0 格式）。

2.2.1 下实测报错：

```
keyword file belongs to a different version of the library. keyword file is `2.1.0` while the library is `2.2.0`.
```

要用得装 pvporcupine **2.1.x** 并做 2.1 的激活绕过（**未做**）。词表：alexa、americano、blueberry、bumblebee、computer、grapefruit、grasshopper、hey barista、hey google、hey siri、jarvis、ok google、pico clock、picovoice、porcupine、terminator。
注意：v2.1 的 americano 有 25712 字节，而 v2.x/4.x 同名文件才 12KB 左右——这是老引擎的模型格式差异，不是损坏。

## 命名

`*.B.ppn` / `*-bak.ppn` 是本地加的后缀，仅为区分来源；ppn 文件内部记录的唤醒词仍是 hi-moss。
