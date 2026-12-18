# Android 平台激活绕过库（armeabi-v7a 2.2.1 + arm64-v8a 4.0.2）

> 2026-12-18 实测于两台 MI 5s Plus（`192.168.2.190` Android 8.0 SDK 26 / `192.168.2.200` Android 9，均 `arm64-v8a` 并支持 32 位 `app_process32`）。
> 用 `app_process32/64` + 自编译 dex 的 JNI harness 直接 `System.load()` 补丁 `.so`，不装 APK。

## 目录

```text
porcupine_android_bypass/
├─ armeabi-v7a/2.2.1/libpv_porcupine.so    # Android 2.2.1（armv7，32 位；CC10 同款）
├─ arm64-v8a/4.0.2/libpv_porcupine.so      # Android 4.0.2（arm64，64 位；仅测试过 arm64）
└─ harness/
   ├─ 2.2.1/TestPv.java            # 4 参数 init：init(key, model, ppn[], sens[])
   └─ 4.0.2/TestPv4.java           # 单条 wav 测试（5 参数 init，多一个 device）
      TestPvBatch.java             # 批量 wav 测试
      ScanAndroid.java             # 批量 ppn 加载探测（只 init/delete，不跑音频）
```

## 补丁明细

| SDK | ABI | 库大小 | 原库 sha256 | 补丁点（文件偏移 = vaddr） | 原指令 / 字节 | 改后指令 / 字节 | 目标（成功路径） | 补丁后 sha256 |
|---|---|---:|---|---|---|---|---|---|
| 2.2.1 | armeabi-v7a | 182,820 | `6f9e214b610a466a…` | `0x9ae8` | `d6 d0`（`beq #0x9a98`） | `d6 e7`（`b #0x9a98`，仅改 `0x9ae9` 1 字节） | `0x9a98`（`movs r4,#0` 状态 0 收尾） | `c2deac0d6ecb2b6d…3b9d40` |
| 4.0.2 | arm64-v8a | 234,336 | `8b8d6d493d1e3911…` | `0xdb94` | `95 f8 ff 34`（`cbz w21, #0xdaa4`） | `c4 ff ff 17`（`b #0xdaa4`，改 0xdb94/0xdb95/0xdb97 3 字节） | `0xdaa4`（`mov w21, wzr`） | `d5b77abb6647395b…befc0f7` |

- 2.2.1 原库取自 `porcupine-android-2.2.1.aar` 的 `jni/armeabi-v7a/libpv_porcupine.so`。补丁前 `r4` 为 license 检查返回值；`beq` 只在 `r4 == 0` 时进成功收尾，改成无条件 `b` 后恒走成功路径。
- 4.0.2 原库取自 Maven Central `ai.picovoice:porcupine-android:4.0.2` 的 `jni/arm64-v8a/libpv_porcupine.so`（同包也有 3.0.3，只分析未打补丁）。`bl 0x12f08` 返回 license 状态到 `w21`，`cbz w21` 原本只在成功时跳成功收尾，改成无条件 `b`。
- 实机验证：2.2.1 → `ver=2.2.0 rate=16000 frame=512`；4.0.2 → `ver=4.0.0 rate=16000 frame=512`；`INIT_OK` 后可正常 `process`（静音返回 `-1`）并命中真实 wav。

## 用法（JNI harness）

1. 编译（需要 JDK + Android build-tools 的 `d8.jar`；**必须把 AAR 的 `classes.jar` 一起打进 dex**，否则缺 `PorcupineNative` 类，`app_process` 会直接退出）：

```bash
JAVAC=/path/to/jdk/bin/javac
D8="java -cp /path/to/build-tools/33.0.2/lib/d8.jar com.android.tools.r8.D8"
$JAVAC --release 8 -cp classes.jar -d out harness/4.0.2/TestPvBatch.java
$D8 --min-api 26 --output dex classes.jar out/ai/picovoice/porcupine/TestPvBatch.class
```

2. 推送到手机 `/data/local/tmp/...`，用 `app_process` 启动：

```bash
# 4.0.2 / arm64（5 参数 init，device 传 ""，不能传 null）
CLASSPATH=/data/local/tmp/a402/batch.dex /system/bin/app_process64 /system/bin \
  ai.picovoice.porcupine.TestPvBatch /data/local/tmp/a402/lib.so \
  /data/local/tmp/a402/zh_v4.0.pv /data/local/tmp/a402/ppn/咖啡_android.ppn \
  /data/local/tmp/a402/wavs 0.5

# 2.2.1 / armeabi-v7a（4 参数 init）
CLASSPATH=/data/local/tmp/pv10/classes.dex /system/bin/app_process32 /system/bin \
  ai.picovoice.porcupine.TestPv /data/local/tmp/pv10/libpv_porcupine_patched.so \
  /data/local/tmp/pv10/porcupine_params_ko.pv /data/local/tmp/pv10/keyword_windows.ppn -
```

- Git Bash 下 adb 推 `/data/...` 路径前先 `export MSYS_NO_PATHCONV=1`，否则会被改写成 Windows 路径。
- 2.2.1 的 AAR `PorcupineNative` 只有 4 参数 `init(key, modelPath, String[] ppn, float[] sens)`；4.0.2 多了 `device` 参数（`init(key, modelPath, String device, String[] ppn, float[] sens)`），传 `""`。
- 4.0.2 的 `porcupine_params.pv`（英文默认模型）在 AAR 的 `res/raw/porcupine_params.pv`；中文模型 `zh_v4.0.pv` 需另外准备（`porcupine_params_zh.pv`，头 `porcupine4.0.0`）。

## 真机实测结果

- 4 个官方中文 Android v4 词（`你好 / 咖啡 / 水饺 / 豪猪_android.ppn`）在 4.0.2 补丁库 + `zh_v4.0.pv` 下全部 `INIT_OK 4.0.0`，70 条 TTS 语料结果与 Linux x86_64 4.0.3 完全一致（明细见 `docs/ppn-android.md`）。
- 第三方合集 512 个 `.ppn` 全量扫描：英文模型 0/512 可加载，中文模型仅上述 4 个可加载；其余为 469 个平台不符 + 39 个 Android 1.5.0 老词（`openSleep/legacy_binary/*_android.ppn`）。
- 第三方 10 个 `.ppn`：Android 2.2.1（armv7）与 Android 4.0.2（arm64）均 10/10 平台不符。

⚠️ 仅供个人设备测试/学习使用；`.ppn` 模型与原生库版权归 Picovoice 及原厂所有。
