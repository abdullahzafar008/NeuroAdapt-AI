@echo off
cd /d "%~dp0"
if exist "Windows-Application\NeuroAdapt-AI-Portable.exe" (
  start "" "Windows-Application\NeuroAdapt-AI-Portable.exe"
  exit /b 0
)
if exist ".venv\Scripts\pythonw.exe" (
  start "" ".venv\Scripts\pythonw.exe" "Source-Code\app.py"
  exit /b 0
)
echo Download the Portable EXE from GitHub Releases, or run SETUP.bat first.
pause
exit /b 1
