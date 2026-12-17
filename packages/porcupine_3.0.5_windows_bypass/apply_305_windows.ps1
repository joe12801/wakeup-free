# pvporcupine 3.0.5 激活绕过补丁应用脚本（Windows x64）
# 用法: powershell -ExecutionPolicy Bypass -File apply_305_windows.ps1
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

$python = $null
foreach ($c in @('python', 'py', 'python3')) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue
    if ($cmd) { $python = $cmd.Source; break }
}
if (-not $python) { Write-Host '[!] 找不到 python'; exit 1 }

$pkg = & $python -c "import pvporcupine, os; print(os.path.dirname(pvporcupine.__file__))" 2>$null
if (-not $pkg) { Write-Host '[!] 没装 pvporcupine：先 pip install pvporcupine==3.0.5'; exit 1 }
$ver = & $python -c "import importlib.metadata as m; print(m.version('pvporcupine'))" 2>$null
Write-Host "[*] pvporcupine 版本: $ver"
if ("$ver" -ne '3.0.5') { Write-Host '[!] 这个补丁只对应 3.0.5，版本不符，未改动'; exit 1 }

$dll = Join-Path $pkg 'lib\windows\amd64\libpv_porcupine.dll'
if (-not (Test-Path $dll)) { Write-Host "[!] 找不到 $dll"; exit 1 }
$size = (Get-Item $dll).Length
if ($size -ne 295936) { Write-Host "[!] DLL 大小 $size != 295936（不是 3.0.5 原版），未改动"; exit 1 }

$bak = "$dll.bak_$(Get-Date -Format yyyyMMddHHmmss)"
Copy-Item $dll $bak -Force
Copy-Item (Join-Path $here 'libpv_porcupine.dll') $dll -Force
Write-Host "[+] 已备份: $bak"
Write-Host '[+] 已替换为激活绕过版 DLL'
Write-Host "[*] 现在 create() 不需要有效 AccessKey（任意非空字符串即可）"
