# Porcupine 2.2.x Windows 补丁应用脚本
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
if (-not $pkg) { Write-Host '[!] 这个 python 没装 pvporcupine：pip install pvporcupine==2.2.1'; exit 1 }
Write-Host "[*] pvporcupine: $pkg"

$dll = Join-Path $pkg 'lib\windows\amd64\libpv_porcupine.dll'
if (-not (Test-Path $dll)) { Write-Host "[!] 找不到 $dll"; exit 1 }

$size = (Get-Item $dll).Length
$src = $null
if ($size -eq 235008) { $src = Join-Path $here '2.2.0\libpv_porcupine.dll' }
elseif ($size -eq 236032) { $src = Join-Path $here '2.2.1\libpv_porcupine.dll' }
else { Write-Host "[!] 未知的 DLL 大小 $size，不是 2.2.x 版本，未改动"; exit 1 }

$bak = "$dll.bak_$(Get-Date -Format yyyyMMddHHmmss)"
Copy-Item $dll $bak -Force
Copy-Item $src $dll -Force
Write-Host "[+] 已备份到: $bak"
Write-Host "[+] 已替换为补丁版: $src"
Write-Host "[*] 中文唤醒词请确保 create() 带 model_path='porcupine_params_zh.pv'"
