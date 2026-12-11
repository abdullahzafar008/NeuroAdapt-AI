@echo off
cd /d "%~dp0"
echo Close NeuroAdapt before copying profiles. Copies contain private data.
pause
powershell -NoProfile -Command "Compress-Archive -Path (Join-Path $env:LOCALAPPDATA 'NeuroAdapt AI\Profiles\*.db') -DestinationPath ('Profiles-'+(Get-Date -Format yyyyMMddHHmmss)+'.zip')"
pause
