@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run INSTALL.bat first. & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install pyinstaller || goto fail
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onedir --windowed --name ARGUS_Play --paths . --collect-all mediapipe --collect-all cv2 --collect-all moderngl --collect-all glcontext argus_play\app.py || goto fail
start "" /wait "dist\ARGUS_Play\ARGUS_Play.exe" --smoke-test
if errorlevel 1 goto fail
start "" /wait "dist\ARGUS_Play\ARGUS_Play.exe" --3d-smoke-test
if errorlevel 78 goto fail
if errorlevel 77 (echo OpenGL 3.3 unavailable on this machine. Compatibility mode remains available.) else if errorlevel 1 goto fail
echo Build and startup test passed.
pause
exit /b 0
:fail
echo Build or startup test failed.
pause
exit /b 1
