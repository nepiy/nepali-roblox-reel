# Installs everything the reels need on Windows 10/11 (64-bit Intel or AMD).  No administrator rights needed.
# NOT TESTED YET on a real Windows computer: read any error and fix it here.
# All of it goes into %USERPROFILE%\.nepali-reel (delete that folder to remove it again).  Safe to run twice.
#   powershell -ExecutionPolicy Bypass -File setup.ps1
$ErrorActionPreference = "Stop"; $ProgressPreference = "SilentlyContinue"
$H = Join-Path $env:USERPROFILE ".nepali-reel"; $Engine = (Resolve-Path (Join-Path $PSScriptRoot "..\engine")).Path; $Py = "$H\py\Scripts\python.exe"
$BV = "5.3.1"; $BSum = "7545c1e6e505297e8ba63d2cd6939daeba6c90c91946a8f6b7ef741e334b8005"; $BUrl = "https://download.blender.org/release/Blender5.3/blender-$BV-windows-x64.zip"
$Pkgs = "numpy==2.5.5","scipy==1.18.1","pillow==13.0.0","uharfbuzz==0.57.0","freetype-py==2.5.1","imageio-ffmpeg==0.8.2"
function Run { param($Exe, [string[]]$A) & $Exe @A; if ($LASTEXITCODE) { throw "$Exe stopped with code $LASTEXITCODE" } }
$env:UV_PYTHON_INSTALL_DIR = "$H\python"; $env:UV_NO_CACHE = "1"; $env:UV_PYTHON_PREFERENCE = "only-managed"
New-Item -ItemType Directory -Force "$H\bin" | Out-Null
if (-not (Test-Path "$H\bin\ffmpeg.exe")) {
  Write-Host "1/2 Python, its packages and ffmpeg..."
  $Uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
  if (-not $Uv) { $env:UV_UNMANAGED_INSTALL = "$H\bin"; Invoke-RestMethod https://astral.sh/uv/install.ps1 | Invoke-Expression; $Uv = "$H\bin\uv.exe" }
  Run $Uv @("venv","--quiet","--allow-existing","--python","3.13","$H\py"); Run $Uv (@("pip","install","--quiet","--python",$Py) + $Pkgs)
  Copy-Item (& $Py -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())") "$H\bin\ffmpeg.exe"
}
if (-not (Test-Path "$H\blender-$BV-windows-x64\blender.exe")) {
  Write-Host "2/2 Blender $BV (about 425 MB, a few minutes)..."
  $Z = "$H\blender.zip"; Invoke-WebRequest $BUrl -OutFile $Z
  if ((Get-FileHash $Z -Algorithm SHA256).Hash.ToLower() -ne $BSum) { Remove-Item $Z; throw "The Blender file does not match Blender's own checksum, so it was not installed. Run this again." }
  Expand-Archive $Z $H -Force; Remove-Item $Z
}
Set-Content "$H\bin\reel.cmd" "@echo off`r`nset E=$Engine`r`nif exist reel.py set E=%CD%`r`n`"$Py`" `"%E%\reel.py`" %*" -Encoding ASCII
Run $Py @("$Engine\reel.py","doctor")
Write-Host "Start a reel with:  $H\bin\reel.cmd new $env:USERPROFILE\my-reel"
