@echo off
cd /d "%~dp0"
if not exist build mkdir build
.venv\Scripts\python -m unittest discover -s Source-Code -p "test_*.py" -v > Test-Reports\tests.log 2>&1
set "rc=%errorlevel%"
type Test-Reports\tests.log
exit /b %rc%
