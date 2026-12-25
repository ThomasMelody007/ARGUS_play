@echo off
cd /d "%~dp0"
git pull --ff-only || (echo Update failed. & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install -e .
pause
