@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Lancez d'abord install.bat. & pause & exit /b 1)
call ".venv\Scripts\activate.bat"
python check.py || (pause & exit /b 1)
echo Ouvrez http://127.0.0.1:5000 dans Google Chrome.
start "" /b cmd /c "ping -n 4 127.0.0.1 >nul & start http://127.0.0.1:5000"
python run.py
pause
