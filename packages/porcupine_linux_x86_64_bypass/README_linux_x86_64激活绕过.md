# pvporcupine Linux x86_64 激活绕过（2.2.1 / 3.0.5 / 4.0.3）

Linux x86_64 的原生库（`lib/linux/x86_64/libpv_porcupine.so`）与 Windows DLL 同源，license 校验失败后只在 `pv_porcupine_init` 里改一条条件跳转即可绕过。

## 补丁点

| 版本 | `pv_porcupine_init` | license 调用 | 判定点原字节 | 改为 | 目标（成功路径） |
|---|---|---|---|---|---|
| 2.2.1 | `0x96b0` | `0xb5b6 call 0x88b0` | `0xb5bf: 0f 85 a0 00 00 00`（jne 失败） | `e9 9b fb ff ff 90` | `0xb15f` |
| 3.0.5 | `0xcd80` | `0xf3a3 call 0xc700` | `0xf3df: 0f 84 0c fc ff ff`（je 失败） | `e9 0d fc ff ff 90` | `0xeff1` |
| 4.0.3 | `0x161b0` | `0x18209 call 0x114c0` | `0x1824c: 0f 84 cb fa ff ff`（je 失败） | `e9 cc fa ff ff 90` | `0x17d1d` |

- 文件偏移与虚拟地址相同（`PT_LOAD` 段 offset=vaddr），可直接按地址改字节。
- 3.0.5 的 wheel 里原本没有 `lib/linux/x86_64/` 目录，pip 安装后目录里只有其他平台的库；替换时若目录不存在需先 `mkdir -p`。
- 4.0.3 的 Python 封装 `import` 时需要 `requests`（`apt-get install python3-requests` 或 pip）。

## 校验

| 版本 | 原 `.so` sha256 | 补丁后 sha256 |
|---|---|---|
| 2.2.1 | `9a71a246a26bf645…69173cbe` | `65225064083f08c9…26299696` |
| 3.0.5 | `2844ebb409ce0bd3…f7adce4` | `a80b38bf89291995…e3c8224f` |
| 4.0.3 | `32d73279e554ffaa…21ad0bad` | `9dec7f3ef4587e62…51ce9021` |

## 用法

```bash
pip3 install pvporcupine==<2.2.1|3.0.5|4.0.3>
sh apply_linux.sh                 # 自动识别版本并备份原 .so
python3 test_smoke.py             # 内置英文词，应 CREATE_OK version=2.2.0 / 3.0.0 / 4.0.0
python3 test_smoke.py <词.ppn> <对应 params.pv>
```

## 实测（jd81，Debian 13 x86_64，AMD EPYC 7551，glibc 2.41，Python 3.13.5）

- 2.2.1：`INIT_OK 2.2.0 16000 512`；Hey GLaDOS（Linux v2.2.0）加载并命中。
- 3.0.5：`INIT_OK 3.0.0 16000 512`；派蒙派蒙（Linux v3.0.0 + `zh_v3.0`）加载并命中。
- 4.0.3：`INIT_OK 4.0.0 16000 512`；官方中文 Linux v4.0.0 四词（你好/咖啡/水饺/豪猪 + `zh_v4.0`）全部加载并命中。

逐条命中/误触明细见 `../../docs/ppn-thirdparty-10-linux.md`。
