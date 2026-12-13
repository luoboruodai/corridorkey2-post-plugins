@echo off
setlocal
rem Locate Python 3.12 and run the CorridorKey 2 AE installer.
py -3.12 -c "import sys" >nul 2>nul
if %ERRORLEVEL%==0 (
  py -3.12 "%~dp0install_ae.py"
  pause
  exit /b %ERRORLEVEL%
)
python -c "import sys; assert sys.version_info[:2]==(3,12)" >nul 2>nul
if %ERRORLEVEL%==0 (
  python "%~dp0install_ae.py"
  pause
  exit /b %ERRORLEVEL%
)
echo [CK2] Python 3.12 is required. Install it from https://www.python.org/downloads/
echo       ^(tick "py launcher" and "Add python.exe to PATH" during setup^), then re-run this file.
pause
exit /b 1
