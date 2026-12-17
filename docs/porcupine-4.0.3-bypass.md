# pvporcupine 4.0.3 Windows 激活绕过

对应包：`packages/porcupine_4.0.3_windows_bypass/`

> 2026-12-18 实测：`create()` 返回成功，`process()` 20 帧不崩，`delete()` 正常；配 v4 词「你好豆包」真实命中（见 `packages/wakeword_windows`）。
> 不需要有效 AccessKey（填任意非空字符串即可）。

## 补丁点（只改 6 字节）

| 项目 | 值 |
|---|---|
| 文件偏移 | `0xD0C1` |
| 原字节 | `0f 84 3b fa ff ff`（`je 0x1d634d702`） |
| 改后 | `e9 3c fa ff ff 90`（`jmp 0x1d634d702; nop`） |
| 位置 | VA `0x1d634dcc1`，`pv_porcupine_init` 内 |

上下文（license manager 调用 → 状态判断 → 成功分支）：

```
1d634dc7c:  callq 0x1d634ada0        ; license/activation manager → eax = status
1d634dc86:  movl  %eax, %r15d
...
1d634dcbe:  testl %r15d, %r15d
1d634dcc1:  je    0x1d634d702        ; ← 这里：状态==0 才走成功
...
1d634d702:  xorl  %r15d, %r15d       ; 成功路径（清零状态）
```

改成无条件跳转后：license 返回任何状态（包括 `ACTIVATION_REFUSED`）都走成功分支，`r15d` 在成功路径被清零 → `pv_porcupine_init` 返回 0。

- 原版 DLL sha256：`28EBEE32C2FA8E366CFCC389EBAEB7943BFC6741632ECDC03C6854F9BF4022C8`
- 补丁 DLL sha256：`1174D99C33576225B9D099911E9E9E41100B881452B4ABC5EB62947B08B1E00F`

## 安装

```powershell
pip install pvporcupine==4.0.3
cd packages\porcupine_4.0.3_windows_bypass
powershell -ExecutionPolicy Bypass -File apply_403_windows.ps1
python test_smoke.py
```

脚本会：定位 `pvporcupine/lib/windows/amd64/libpv_porcupine.dll` → 备份为 `.bak_<时间>` → 覆盖为补丁版。

## 用法（中文 v4 模型示例）

```python
import pvporcupine
handle = pvporcupine.create(
    access_key="x",                                  # 非空即可，不再校验
    keyword_paths=[r"packages\zh_wakewords\v4_windows\你好豆包_zh_windows_v4_0_0.ppn"],
    model_path=r"packages\zh_wakewords\v4_windows\porcupine_params_zh.pv",
    sensitivities=[0.5],
)
print(handle.sample_rate, handle.frame_length)        # 16000 512
# idx = handle.process(frame)  # -1 未命中，>=0 命中第几个词
handle.delete()
```

内置英文词也可以：`pvporcupine.create(access_key="x", keywords=["porcupine"])` → `CREATE_OK`。

## 兼容性说明

- 这是 **4.0.3** 的 Windows x64 库。v2.2.0 的 `.ppn`（hi-moss、xiaoqi 等）**仍不认**
  （版本检查 `File is '2.2.0' while library is '4.0.0'`，是另一个本地检查，与激活无关）。
- 中文 v4 Windows 词（`packages/zh_wakewords/v4_windows/`）与 v4 zh 参数直接可用：
  你好豆包 / 再见吧 / 早中晚。
- 其它平台（树莓派 / Linux / macOS）的同款补丁待做（4.0.3 包里有对应 `.so`/`.dylib`）。

## 回滚

```powershell
$dll = "$(python -c 'import pvporcupine,os;print(os.path.dirname(pvporcupine.__file__))')\lib\windows\amd64\libpv_porcupine.dll"
Copy-Item "$dll.bak_*" $dll -Force   # 选最新备份
```
或直接 `pip install --force-reinstall --no-deps pvporcupine==4.0.3`。
