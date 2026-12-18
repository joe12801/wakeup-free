# Android 平台 `.ppn` 实测（MI 5s Plus × 2，Android 2.2.1 / 4.0.2 补丁库）

> 测试日期：2026-12-18。测试机：`192.168.2.190`（Android 8.0，SDK 26）与 `192.168.2.200`（Android 9，SDK 28），两台均为 MI 5s Plus（`natrium`，`arm64-v8a`，支持 `app_process32` 与 `app_process64`，已 root）。
> 结论：Android 平台补做了 **2.2.1（armeabi-v7a）** 与 **4.0.2（arm64-v8a）** 两个激活绕过库；第三方合集 512 个 `.ppn` 里 **只有 4 个官方中文 Android v4 词**（你好 / 咖啡 / 水饺 / 豪猪）能加载，TTS 命中与 Linux x86_64 一致；第三方 10 个 `.ppn` 在 Android 2.2.1 与 4.0.2 上均 **10/10 平台不符**。
> 补丁库、harness 源码与安装说明见 `packages/porcupine_android_bypass/`。

---

## 1. 测试环境与方法

| 设备 | 系统 | 架构 | 用途 |
|---|---|---|---|
| `192.168.2.190` | Android 8.0（SDK 26） | `arm64-v8a` + `armeabi-v7a` | 主测试机：2.2.1（`app_process32`）+ 4.0.2（`app_process64`）、4 词 TTS、512 词扫描 |
| `192.168.2.200` | Android 9（SDK 28，Magisk root） | `arm64-v8a` + `armeabi-v7a` | 对照机：4.0.2 四词加载、512 词扫描、10 词验证 |

- 测试方式：不用装 APK，把补丁 `.so` 与自编译 dex 的 JNI harness 推到 `/data/local/tmp`，用系统自带的 `app_process32` / `app_process64` 以 `CLASSPATH=classes.dex` 方式启动（`System.load(lib.so)` 后调 `PorcupineNative.init/process/delete`）。
- 测试 key 与其它平台同一串格式合法的 32 字节 base64（`s+tdpr…`），补丁库对 key 只校验格式；灵敏度统一 **0.5**；TTS 语料为 edge-tts 合成 + ffmpeg 转 16 kHz 单声道 s16。
- `.190` 中途重启过一次，`/data/local/tmp` 下文件保留，测试结果不受影响；`.190` 与 `.200` 的 512 词扫描结果逐行一致。

### 1.1 JNI 接口差异

| SDK | ABI | `PorcupineNative.init` 签名 | Java 侧注意 |
|---|---|---|---|
| 2.2.1 | armeabi-v7a | `init(key, modelPath, String[] ppn, float[] sens)` | 4 参数；harness `TestPv.java` |
| 4.0.2 | arm64-v8a | `init(key, modelPath, String device, String[] ppn, float[] sens)` | 5 参数，`device` 传 `""`（传 `null` 会崩） |

- 4.0.2 的 `PorcupineNative` 与 `Porcupine` 等类在 AAR 的 `classes.jar` 里；用 `d8` 打 dex 时必须把 `classes.jar` 一并传入，只打自己的 `TestPv*.class` 会因缺类在 `app_process64` 静默退出。
- 4.0.2 的英文默认参数在 AAR `res/raw/porcupine_params.pv`；中文模型 `zh_v4.0.pv` 取自 Picovoice 仓库 `v4.0` tag 的 `porcupine_params_zh.pv`（头 `porcupine4.0.0`）。

## 2. Android 补丁点（新增）

| SDK | ABI | 库大小 | 原库 sha256 | 补丁点 | 原指令 / 字节 | 改后指令 / 字节 | 目标 | 补丁后 sha256 |
|---|---|---:|---|---|---|---|---|---|
| 2.2.1 | armeabi-v7a | 182,820 | `6f9e214b610a466a…` | `0x9ae8` | `d6 d0`（`beq #0x9a98`） | `d6 e7`（`b #0x9a98`；只改 `0x9ae9` 1 字节） | `0x9a98`（`movs r4,#0`，状态 0 收尾） | `c2deac0d6ecb2b6d…3b9d40` |
| 4.0.2 | arm64-v8a | 234,336 | `8b8d6d493d1e3911…` | `0xdb94` | `95 f8 ff 34`（`cbz w21, #0xdaa4`） | `c4 ff ff 17`（`b #0xdaa4`；改 3 字节） | `0xdaa4`（`mov w21, wzr`） | `d5b77abb6647395b…befc0f7` |

- 2.2.1 原库来自 `porcupine-android-2.2.1.aar` 的 `jni/armeabi-v7a/libpv_porcupine.so`（CC10 同款 32 位库，此前已有补丁，本次在 `.190` 上再验证）。
- 4.0.2 原库来自 Maven Central `ai.picovoice:porcupine-android:4.0.2` 的 `jni/arm64-v8a/libpv_porcupine.so`。`pv_porcupine_init` 内 `bl 0x12f08` 把 license 状态返回到 `w21`，`cbz w21, #0xdaa4` 只在成功时跳 `mov w21, wzr` 收尾，改为无条件 `b` 即绕过。
- 实机：2.2.1 → `ver=2.2.0 rate=16000 frame=512`、`INIT_OK`；4.0.2 → `ver=4.0.0 rate=16000 frame=512`、`INIT_OK`、静音帧 `process=-1`。
- 只做了这两个版本/ABI；3.0.3 的 AAR 已下载但合集里没有 Android v3 词，未打补丁（见 §3）。

## 3. 第三方合集 512 个 `.ppn` 全量扫描（Android 4.0.2 arm64 补丁库）

用 `ScanAndroid` 对 `ppn_thirdparty_collection.zip` 解压出的全部 512 个 `.ppn` 逐个 `init` 后立即 `delete`，`.190`（Android 8.0）与 `.200`（Android 9）两台都跑了一遍，结果完全一致：

| 参数文件 | 可加载 | 失败分类 |
|---|---:|---|
| 英文默认 `porcupine_params.pv` | **0 / 512** | 469 平台不符；39 版本不符（`File is 1.5.0 while library is 4.0.0`）；4 语言不符（即 4 个中文词用英文模型加载） |
| 中文 `zh_v4.0.pv` | **4 / 512** | 469 平台不符；39 版本不符（同上）；其余 508 失败 |

可加载的 4 个（全部 `INIT_OK 4.0.0`）：

| 序号 | 合集内路径 | 版本 |
|---|---|---|
| 0011 | `files\Picovoice\porcupine\keyword_files_zh\android\你好_android.ppn` | v4.0.0 |
| 0012 | `files\Picovoice\porcupine\keyword_files_zh\android\咖啡_android.ppn` | v4.0.0 |
| 0013 | `files\Picovoice\porcupine\keyword_files_zh\android\水饺_android.ppn` | v4.0.0 |
| 0014 | `files\Picovoice\porcupine\keyword_files_zh\android\豪猪_android.ppn` | v4.0.0 |

- 39 个版本不符的全是 `files\tomasero\openSleep\legacy_binary\*_android.ppn`（v1.5.0 的远古 Android 词，Android 1.5 库已无从获取，跳过）。
- 汇总里**没有任何** `File is 2.2.0 / 3.0.0 while library is 4.0.0` 的 Android 词，说明合集里不存在 Android v2.x / v3.x 词；因此 2.2.1 库与未打补丁的 3.0.3 库在合集里都找不到可加载的新词。
- 失败报错文本（供比对）：`Keyword file (.ppn) file has incorrect format or belongs to a different platform.`（平台不符，错误码 `00000069`）/ `Keyword file (.ppn) file belongs to a different version of the library. File is '1.5.0' while library is '4.0.0'.`（版本不符，`0000006A`）。

## 4. 官方中文 Android v4 四词 TTS 实测（`.190`，Android 4.0.2 + `zh_v4.0`，灵敏度 0.5）

语料：每个词跑同一套 70 条 wav = 本词 7 音色单念 + 本词 6 条句内（3 音色 × 2 句）+ 其它 3 词 21 条单念 + 其它 3 词 18 条句内 + 18 条近音/负样本。

| 唤醒词 | 单念（7 音色） | 句内 | 其它 3 词（单念+句内 39 条） | 近音/负样本误触 | 漏检 |
|---|---:|---:|---:|---:|---|
| 你好 | **7/7** | 5/6 | 0/39 | 2/18（`尼好` ×2 音色） | 句内 `你好，帮我放首歌。`（Yunxi） |
| 咖啡 | **6/7** | 4/6 | 0/39 | 3/18（`咖啡厅` ×1、`卡飞` ×2） | 单念缺东北音色 Xiaobei；句内 `咖啡，帮我放首歌。` / `咖啡，现在几点了？`（Yunxi） |
| 水饺 | **7/7** | 6/6 | 0/39 | 3/18（`水脚` ×2、`睡觉` ×1） | — |
| 豪猪 | **7/7** | 6/6 | 0/39 | 4/18（`毫猪` ×2、`豪竹` ×2） | — |

- 四词交叉互听 0 误触；误触全部是同音/近音字，模式和 Linux x86_64（4.0.3 + `zh_v4.0`）逐项一致。
- `.190` 重启前跑完、重启后复核：`out402.txt` 4 个 `INIT_OK` + 280 行 `WAV`（4×70）完整；`你好_android.ppn` 重启后再跑 `INIT_OK handle=...`。

## 5. 第三方 10 个 `.ppn` 在 Android

| 引擎 | 设备 | 结果 |
|---|---|---|
| Android 2.2.1（armeabi-v7a 补丁，`app_process32`） | `.190` | 10/10 失败：`incorrect format or belongs to a different platform` |
| Android 4.0.2（arm64-v8a 补丁，`app_process64`，中文/英文参数都试过） | `.190`、`.200` | 10/10 失败：同上（含 `Wakeup.ppn`、`Hey-Loki.ppn`、`keyword_windows.ppn`、`hey-glad-os_en_linux_v2_2_0.ppn`、`keyword.ppn`、`keyword_linux.ppn`、`hey-pipi.ppn`、`hey-pee-dar.ppn`、`EduPin.ppn`、`Hello-My-Car_en_mac_v3_0_0.ppn`） |

结合 `docs/ppn-thirdparty-10-linux.md` 的矩阵：这 10 个里 9 个可用，但**没有一个属于 Android 平台**；Android 上可用的词需另行准备 Android 平台 `.ppn`（如官方 4 个中文 Android v4 词，或自己用 Picovoice Console 按 Android 平台生成）。

## 6. 复现

```bash
# 1) 4.0.2: 解 AAR → classes.jar + 原库 → 打补丁（0xdb94 3 字节）→ 用 d8 打 dex（classes.jar 必须一起打）
#    见 packages/porcupine_android_bypass/README_android激活绕过.md

# 2) 推送到手机（Git Bash 记得关路径转换）
export MSYS_NO_PATHCONV=1
adb -s 192.168.2.190:5555 push classes.dex /data/local/tmp/a402/scan.dex
adb -s 192.168.2.190:5555 push libpv_porcupine_4.0.2_arm64_patched.so /data/local/tmp/a402/lib.so

# 3) 全量扫描 512 个 ppn
adb -s 192.168.2.190:5555 shell 'cd /data/local/tmp/a402 && CLASSPATH=/data/local/tmp/a402/scan.dex \
  /system/bin/app_process64 /system/bin ai.picovoice.porcupine.ScanAndroid \
  /data/local/tmp/a402/lib.so /data/local/tmp/a402/zh_v4.0.pv /data/local/tmp/a402/scanppn > scan_zh.txt 2>&1'

# 4) 4 词批量 TTS（70 条/词）
adb -s 192.168.2.190:5555 shell 'cd /data/local/tmp/a402 && CLASSPATH=/data/local/tmp/a402/batch.dex \
  /system/bin/app_process64 /system/bin ai.picovoice.porcupine.TestPvBatch \
  /data/local/tmp/a402/lib.so /data/local/tmp/a402/zh_v4.0.pv \
  "/data/local/tmp/a402/ppn/咖啡_android.ppn" /data/local/tmp/a402/wavs 0.5'
```

- 本地结果留档：`.tmp/pv_android/out402.txt`（4 词 280 行）、`scan_en.txt`/`scan_zh.txt`（`.200`）、`scan_en_190.txt`/`scan_zh_190.txt`（`.190`，与 `.200` 逐行一致）、`scanmap.json`（序号→合集路径映射）。
- 未做/限制：只测 TTS 合成音；只做 2.2.1 armeabi-v7a 与 4.0.2 arm64-v8a 两个 ABI/版本（4.0.2 的 armeabi-v7a、3.0.3 的 arm64 未打补丁）；`.200` 只做了加载与扫描，TTS 以 `.190` 为准。
