# Installs everything the reels need on Windows 10/11 (64-bit Intel or AMD).  No administrator rights needed.
# All of it goes into %USERPROFILE%\.nepali-reel (delete that folder to remove it again).  Safe to run twice: finished steps are skipped.
#   powershell -ExecutionPolicy Bypass -File setup.ps1 -Check     only show what is missing
#   powershell -ExecutionPolicy Bypass -File setup.ps1            download and install it (about 0.6 GB)
param([switch]$Check)
$ErrorActionPreference = "Stop"; $ProgressPreference = "SilentlyContinue"
$H = Join-Path $env:USERPROFILE ".nepali-reel"; $Engine = (Resolve-Path (Join-Path $PSScriptRoot "..\engine")).Path; $Py = "$H\py\Scripts\python.exe"; $Ff = "$H\bin\ffmpeg.exe"
$BV = "5.3.1"; $BSum = "7545c1e6e505297e8ba63d2cd6939daeba6c90c91946a8f6b7ef741e334b8005"; $BUrl = "https://download.blender.org/release/Blender5.3/blender-$BV-windows-x64.zip"
$Pkgs = "numpy==2.5.5","scipy==1.18.1","pillow==13.0.0","uharfbuzz==0.57.0","freetype-py==2.5.1","imageio-ffmpeg==0.8.2"
if ($env:PROCESSOR_ARCHITECTURE -ne "AMD64" -and $env:PROCESSOR_ARCHITEW6432 -ne "AMD64") { throw "This needs 64-bit Windows on an Intel or AMD processor. This computer has: $env:PROCESSOR_ARCHITECTURE" }
function Run { param($Exe, [string[]]$A) & $Exe @A; if ($LASTEXITCODE) { throw "$Exe stopped with code $LASTEXITCODE" } }
function Works { param($Exe, [string[]]$A) if (-not (Test-Path $Exe)) { return $false }; $E = $ErrorActionPreference; $ErrorActionPreference = "SilentlyContinue"; try { & $Exe @A 2>&1 | Out-Null; $LASTEXITCODE -eq 0 } catch { $false } finally { $ErrorActionPreference = $E } }
function HavePy { Works $Py @("-c","import numpy,scipy,PIL,uharfbuzz,freetype,imageio_ffmpeg") }
function HaveFf { Works $Ff @("-version") }
function BlenderPath {
  # Blender 5.3 or a later 5.x: the one this script installed, or one that is already on the computer
  foreach ($b in @("$H\blender-$BV-windows-x64\blender.exe") + @(Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender 5.*\blender.exe" -ErrorAction SilentlyContinue | ForEach-Object FullName)) {
    if ((Test-Path $b) -and ((& $b -v | Select-Object -First 1) -match "Blender 5\.(\d+)") -and [int]$Matches[1] -ge 3) { return $b }
  }
}
if ($Check) {
  $b = BlenderPath; if ($b) { "ok       Blender: $b" } else { "MISSING  Blender $BV (about 425 MB)" }
  if (HavePy) { "ok       Python and its packages" } else { "MISSING  Python and its packages (about 150 MB)" }
  if (HaveFf) { "ok       ffmpeg" } else { "MISSING  ffmpeg (comes with the Python packages)" }
  Get-CimInstance Win32_VideoController -ErrorAction SilentlyContinue | ForEach-Object { "graphics " + $_.Name }
  exit 0
}
$Free = [math]::Floor((New-Object IO.DriveInfo $env:USERPROFILE.Substring(0,1)).AvailableFreeSpace / 1GB); if ($Free -lt 5) { throw "Only $Free GB free. Please free up at least 5 GB first." }
$env:UV_PYTHON_INSTALL_DIR = "$H\python"; $env:UV_NO_CACHE = "1"; $env:UV_PYTHON_PREFERENCE = "only-managed"
$env:PYTHONUTF8 = "1"; [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
New-Item -ItemType Directory -Force "$H\bin" | Out-Null
if (HavePy) { Write-Host "1/3 Python: already there" } else {
  Write-Host "1/3 Python and its packages..."
  $Uv = (Get-Command uv -ErrorAction SilentlyContinue).Source; if (-not $Uv -and (Test-Path "$H\bin\uv.exe")) { $Uv = "$H\bin\uv.exe" }
  if (-not $Uv) { $env:UV_UNMANAGED_INSTALL = "$H\bin"; Invoke-RestMethod https://astral.sh/uv/install.ps1 | Invoke-Expression; $Uv = "$H\bin\uv.exe" }
  Run $Uv @("venv","--quiet","--allow-existing","--python","3.13","$H\py"); Run $Uv (@("pip","install","--quiet","--python",$Py) + $Pkgs)
}
if (HaveFf) { Write-Host "2/3 ffmpeg: already there" } else { Write-Host "2/3 ffmpeg..."; Run $Py @("-c","import sys,shutil,imageio_ffmpeg as f; shutil.copy(f.get_ffmpeg_exe(),sys.argv[1])",$Ff) }
if (BlenderPath) { Write-Host "3/3 Blender: already there" } else {
  Write-Host "3/3 Blender $BV (about 425 MB, a few minutes)..."
  $Z = "$H\blender.zip"; function Whole { (Test-Path $Z) -and (Get-FileHash $Z -Algorithm SHA256).Hash.ToLower() -eq $BSum }
  if (-not (Whole)) {
    # curl comes with Windows and carries on where a broken download stopped; it is given no folder name, because some versions cannot read every letter
    if (Get-Command curl.exe -ErrorAction SilentlyContinue) { Push-Location $H; try { & curl.exe -fsSL --retry 3 -C - -o blender.zip $BUrl } finally { Pop-Location } }
    if (-not (Whole)) { if (Test-Path $Z) { Remove-Item $Z }; Invoke-WebRequest $BUrl -OutFile $Z -UseBasicParsing }
    if (-not (Whole)) { Remove-Item $Z; throw "The Blender file does not match Blender's own checksum, so it was not installed. Run this again." }
  }
  # Unpacked next door and moved when complete, so an interrupted run never leaves half a Blender behind
  $N = "$H\new"; $D = "$H\blender-$BV-windows-x64"; foreach ($x in $N,$D) { if (Test-Path $x) { Remove-Item $x -Recurse -Force } }
  Add-Type -AssemblyName System.IO.Compression.FileSystem; [IO.Compression.ZipFile]::ExtractToDirectory($Z, $N); Move-Item "$N\blender-$BV-windows-x64" $D; Remove-Item $N -Recurse -Force; Remove-Item $Z
}
# reel.cmd (for PowerShell and cmd) and reel (for Git Bash) hold no folder names, and start.py holds them as plain ASCII, so any letters in the Windows user name are fine.
$E = & $Py -c "import sys; print(ascii(sys.argv[1]))" $Engine
Set-Content "$H\bin\start.py" "import os,sys,subprocess`r`nE=$E`r`nif os.path.exists('reel.py'): E=os.getcwd()`r`nsys.exit(subprocess.run([sys.executable,os.path.join(E,'reel.py'),*sys.argv[1:]]).returncode)" -Encoding ASCII
Set-Content "$H\bin\reel.cmd" "@echo off`r`n`"%~dp0..\py\Scripts\python.exe`" `"%~dp0start.py`" %*" -Encoding ASCII
[IO.File]::WriteAllText("$H\bin\reel", "#!/bin/sh`nD=`"`$(cd `"`$(dirname `"`$0`")`" && pwd)`"`nexec `"`$D/../py/Scripts/python.exe`" `"`$D/start.py`" `"`$@`"`n")
Run $Py @("$Engine\reel.py","doctor")
Write-Host "Start a reel with:  $H\bin\reel.cmd new $env:USERPROFILE\my-reel"
