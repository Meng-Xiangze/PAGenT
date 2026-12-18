@echo off
setlocal
cd /d "%~dp0"
set "APP=%~dp0app"
if not exist "%APP%\dft\requirements.txt" set "APP=%~dp0"
if not exist "%APP%\dft\requirements.txt" goto error
if not exist ".dft\Scripts\python.exe" (
  python -m venv ".dft"
  if errorlevel 1 goto error
)
".dft\Scripts\python.exe" -m pip install -r "%APP%\dft\requirements.txt"
if errorlevel 1 goto error
".dft\Scripts\python.exe" -I -B -X utf8 "%APP%\dft\stationary.py" --probe
if errorlevel 1 goto error
echo PySCF is ready. Restart PAGenT.
if "%~1"=="" pause
exit /b 0
:error
echo Check the system Python, network and available space. See START-HERE.txt.
if "%~1"=="" pause
exit /b 1
