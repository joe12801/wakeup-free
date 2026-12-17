# pvporcupine 2.2.1 Windows 激活绕过（过补丁+激活绕过，按 2.2.1 制作）
# 用法: powershell -ExecutionPolicy Bypass -File apply_windows.ps1
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

$python = $null
foreach ($c in @('python', 'py', 'python3')) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue
    if ($cmd) { $python = $cmd.Source; break }
}
if (-not $python) { Write-Host '[!] 找不到 python'; exit 1 }

$pkg = & $python -c "import pvporcupine, os; print(os.path.dirname(pvporcupine.__file__))" 2>$null
if (-not $pkg) { Write-Host '[!] 没装 pvporcupine：先 pip install pvporcupine==2.2.1'; exit 1 }
$ver = & $python -c "import importlib.metadata as m; print(m.version('pvporcupine'))" 2>$null
Write-Host "[*] pvporcupine 版本: $ver"
if ("$ver" -ne '2.2.1') { Write-Host '[!] 本补丁只对应 2.2.1，版本不符，未改动'; exit 1 }

$dll = Join-Path $pkg 'lib\windows\amd64\libpv_porcupine.dll'
if (-not (Test-Path $dll)) { Write-Host "[!] 找不到 $dll"; exit 1 }
$size = (Get-Item $dll).Length
if ($size -ne 236032) { Write-Host "[!] DLL 大小 $size != 236032（不是 2.2.1 原版），未改动"; exit 1 }

$bak = "$dll.bak_$(Get-Date -Format yyyyMMddHHmmss)"
Copy-Item $dll $bak -Force
Copy-Item (Join-Path $here 'windows\2.2.1\libpv_porcupine.dll') $dll -Force
Write-Host "[+] 已备份: $bak"
Write-Host '[+] 已替换为 2.2.1 激活绕过版 DLL'
Write-Host "[*] create 时用任意格式合法的 base64 key（如原 AccessKey）即可"
