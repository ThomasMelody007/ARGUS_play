@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.12 -m venv .venv || goto fail
)
.venv\Scripts\python.exe -m pip install --upgrade pip || goto fail
.venv\Scripts\python.exe -m pip install -e . || goto fail
echo ARGUS Play installed.
pause
exit /b 0
:fail
echo Setup failed. Install Python 3.12 and check your connection.
pause
exit /b 1
