@echo off
cd /d "%~dp0"
.venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed --onedir --name NeuroAdapt --icon Source-Code\logo.ico --add-data "Source-Code\logo.ico:." --collect-all xgboost --hidden-import sklearn.utils._cython_blas --hidden-import sklearn.tree._utils --hidden-import sklearn.neighbors._partition_nodes Source-Code\app.py > build.log 2>&1
if errorlevel 1 exit /b 1
.venv\Scripts\python Source-Code\package.py
