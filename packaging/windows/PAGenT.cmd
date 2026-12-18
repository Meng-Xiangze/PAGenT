@echo off
setlocal
set "PYTHONUTF8=1"
set "PAGENT_HOME=%~dp0"
if not defined PAGENT_DFT_PYTHON if exist "%PAGENT_HOME%.dft\Scripts\python.exe" set "PAGENT_DFT_PYTHON=%PAGENT_HOME%.dft\Scripts\python.exe"
if not defined POLYMER_MECHANISM_CONNECTION if not exist "%PAGENT_HOME%app\work\mechanism_agent_private\connection.json" if not exist "%LOCALAPPDATA%\mechanism_agent_private\connection.json" set "POLYMER_MECHANISM_CONNECTION=%LOCALAPPDATA%\PAGenT\model\connection.json"
"%PAGENT_HOME%python\python.exe" "%PAGENT_HOME%app\PAGenT.py" %*
set "PAGENT_EXIT=%ERRORLEVEL%"
if not "%PAGENT_EXIT%"=="0" if "%~1"=="" pause
exit /b %PAGENT_EXIT%
