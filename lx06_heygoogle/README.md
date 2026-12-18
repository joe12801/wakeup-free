# LX06 小爱音箱 · 小智项目唤醒词改为 Porcupine「hey google」

> 2026-12-19 在 LX06（`192.168.2.172`，armv7l / glibc 2.25）小智项目上部署并端到端实测通过。
> 原 sherpa-onnx 文本 KWS「小智小智 / 你好小智」已替换为本地 Porcupine 唤醒词 **hey google**。

## 改了什么

| 位置 | 说明 |
|---|---|
| `/data/lx06-pv/`（新增，约 1.1 MB） | `pv_gate`（待机监听守护）、`libpv_porcupine.so`（3.0.5 arm32 skip-license 版）、`porcupine_params.pv`（v3.0.0 英文模型）、`hey-google.ppn`（v3.0.0 官方内置词，4064 B） |
| `/data/lx06-xz/gate.sh` | `start_kws` 从 sherpa-onnx KWS 改为 `arecord -D noop -f S16_LE -r 16000 -c 1 \| pv_gate ...` 喂帧；命中后写 `/tmp/open-xiaoai/kws.log` 并进入 `run_session`；`XZ_WAKE_TEXT` 改为 `hey google`；原文件备份为 `gate.sh.kws.bak` |
| 删除 `/data/lx06-kws/` 与 `/tmp/lx06-kws/` | 释放 11 MB；`/data` 余量 628 KB → **8872 KB（31%）**，可用内存 34 MB → **51 MB** |

`gate.sh` 其余逻辑（`run_session`、音乐 MCP 脚本、`gate.lock`、会话结束后恢复监听）保持不变。

## 目录内容

```
lx06_heygoogle/
├─ gate.sh              # 改造后的门卫脚本（部署到 /data/lx06-xz/gate.sh）
├─ gate.sh.kws.bak      # 原 sherpa-onnx KWS 版本（回滚用，部署为 gate.sh.kws.bak）
├─ pv_gate.c            # 待机监听守护源码（dlopen Porcupine，喂 512 帧，命中写日志）
├─ build.sh             # 交叉编译 pv_gate 的命令（NDK clang，armv7a -nostdlib）
├─ prebuilt/
│  ├─ pv_gate           # 已编译二进制（5,240 B）
│  ├─ libpv_porcupine.so# 3.0.5 arm32 cortex-a53，skip-license 版（145,736 B）
│  ├─ hey-google.ppn    # 官方内置 hey google 词（v3.0.0，4,064 B）
│  └─ (porcupine_params.pv 未入库，见下方“部署”从 zip 取)
├─ test/
│  ├─ gen_tts.py        # edge-tts + ffmpeg 生成 38 条正负样本（16k s16le）
│  └─ sens305.txt       # 灵敏度 0.3~0.7 逐条命中矩阵原始数据
└─ SHA256SUMS
```

### prebuilt/libpv_porcupine.so 说明

- 与实测记录 [`docs/lx06-arm32-ppn.md`](../docs/lx06-arm32-ppn.md) 中交付包里的 arm32 3.0.5 库同源（原库仅差激活补丁）：
  - 交付包版（`7cbab4e8…`）：只改 `0xC783` 一字节 `e1→e3`（`mov r10,r0` → `mov r10,#0`），**仍带联网校验逻辑**，离线时可能卡在请求超时；
  - 本目录版（`69a51f69…`）：改 `0xC778` 4 字节 `bl 0x9AE8`（`ebfff4da`）→ `mov r0,#0`（`e3b00000`），直接跳过许可校验调用，**不发起网络请求**，断网也能立即初始化。
- 若需要自行生成该版本：把原 `libpv_porcupine.so` 的 `0xC778` 起 4 字节写成 `00 00 b0 e3`（小端 `E3B00000`）即可。

## 构建 pv_gate

见 `build.sh`（Windows Git Bash + Android NDK r26d）：

```sh
CLANG=/d/android-build/android-ndk-r26d/toolchains/llvm/prebuilt/windows-x86_64/bin/clang.exe
"$CLANG" --target=armv7a-linux-gnueabihf -O2 -fPIE -pie -nostdlib \
  -Wl,--dynamic-linker=/lib/ld-linux-armhf.so.3 \
  -Wl,--unresolved-symbols=ignore-all -Wl,--no-as-needed \
  <sysroot>/libdl-2.25.so <sysroot>/libc-2.25.so -o pv_gate pv_gate.c
```

- 依赖仅 `libc.so.6` / `libdl.so.2`；设备端 glibc 2.25 可直接运行。
- **arm32 注意**：`logmsg` 用 `snprintf("%ld000@%s\n", tv[0], ...)` 拼毫秒时间戳；早期手写 64 位除法会拉入 `__aeabi_uldivmod` 导致 `-nostdlib` 链接不过，`time()` 毫秒值在 32 位下会溢出。

## 部署（设备上）

```sh
# 1) 准备 /data/lx06-pv
mkdir -p /data/lx06-pv
# 上传 prebuilt/pv_gate、prebuilt/libpv_porcupine.so、prebuilt/hey-google.ppn
# 从 lx06_arm32_ppn_2026-12-18.zip 取 params/en_v3.0.0_porcupine_params.pv 上传为 /data/lx06-pv/porcupine_params.pv
chmod 755 /data/lx06-pv/pv_gate
chmod 644 /data/lx06-pv/libpv_porcupine.so /data/lx06-pv/porcupine_params.pv /data/lx06-pv/hey-google.ppn

# 2) 替换 gate.sh（保留原版备份）
cp /data/lx06-xz/gate.sh /data/lx06-xz/gate.sh.kws.bak   # 仓库里已有同名备份可直接上传
# 上传 lx06_heygoogle/gate.sh 到 /data/lx06-xz/gate.sh
chmod 755 /data/lx06-xz/gate.sh

# 3) 停旧进程并重启（init.sh 拉起 gate.sh）
for p in $(ps w | grep -E "gate[.]sh|pv_gat[e]|arecord -D noo[p]|kws --model-typ[e]" | grep -v awk | awk '{print $1}'); do kill -9 $p; done
rm -f /tmp/lx06-xz.pid
sh /data/init.sh

# 4) 确认
ps w | grep -E "gate[.]sh|pv_gat[e]|arecord" | grep -v grep
tail -3 /tmp/lx06-xz/gate.log
```

- `pv_gate` 启动会向日志写一行 `<ms>@__STARTED__`，`gate.sh` 轮询时会忽略它；真实命中的格式为 `<ms>@hey google`。
- `gate.sh` 在 `run_session` 前调用 `/data/lx06/apps/meow_music.sh pause_for_wake`，会话结束后 `resume_after_session`（音乐功能原有逻辑，非本次改动）。
- 可在 `start_kws` 的 `0.5` 参数调整灵敏度；实测 0.3~0.7 结果一致，保持 0.5 即可。

## 实测结果（LX06 真机，3.0.5 skip + hey-google v3，sens 0.5）

- **正样本 10/10 命中**：8 个英文音色「Hey Google.」+ 2 句「Hey Google, what's the weather like today?」
- **近似词也会触发**（模型本身特性）：`hi google` 3/3、`ok google` 3/3、`hey boogle` 2/3（0.3 灵敏度下；0.5 时 3/3）
- **0 误触**：`hey siri`、`hey goo`、`hey good girl`、`hey googleplex`、`a google search`、3 篇英文中性长段（约 2900 帧）、中文（小爱同学 / 小智小智 / 你好小智）
- **端到端**：通过原生媒体播放器外放 TTS「Hey Google」→ `gate.log` 出现 `wake hit: ...@hey google` → `xz_client` 会话启动 → `talk.log` 记录 `user: hey google` → 小智中文回复；真实对话正常，`session end rc=0` 后自动恢复待机监听。

逐条原始矩阵见 `test/sens305.txt`；完整平台实测记录见 [`docs/lx06-arm32-ppn.md`](../docs/lx06-arm32-ppn.md)。

## 回滚

```sh
cp /data/lx06-xz/gate.sh.kws.bak /data/lx06-xz/gate.sh
chmod 755 /data/lx06-xz/gate.sh
rm -f /tmp/lx06-xz.pid
sh /data/init.sh
```

原 `gate.sh.kws.bak` 内含 `ensure_kws`：若 `/data/lx06-kws` 已删除，它会从 gitee 重新下载 `kws.tar.gz` 到 `/tmp/lx06-kws`（并迁移到 `/data/lx06-kws/kws`）。`/data/lx06-pv/` 可不删，不影响旧脚本。
