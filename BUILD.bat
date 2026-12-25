@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m pip install pyinstaller
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onedir --windowed --name ARGUS_Play --paths . --collect-all mediapipe --collect-all cv2 argus_play\app.py
pause
