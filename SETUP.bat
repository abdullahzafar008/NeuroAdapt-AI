@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
if not exist .venv\Scripts\python.exe (
  echo Install Python 3.12 with the Windows Python launcher and try again.
  pause
  exit /b 1
)
.venv\Scripts\python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency setup failed. Review the error above.
  pause
  exit /b 1
)
echo Setup complete. Double-click START.bat to run NeuroAdapt AI.
pause
