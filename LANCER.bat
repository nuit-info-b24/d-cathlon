@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".env" copy ".env.example" ".env" >nul
findstr /r /c:"^XAI_API_KEY=." ".env" >nul || (
  echo Collez votre cle apres XAI_API_KEY= puis enregistrez et fermez le Bloc-notes.
  start /wait notepad ".env"
)
netstat -an | findstr /r /c:":3306 .*LISTENING" >nul || (
  if exist "C:\xampp\mysql_start.bat" (
    echo Demarrage de MySQL...
    start "MySQL XAMPP" /min /d "C:\xampp" cmd /c mysql_start.bat
    ping -n 9 127.0.0.1 >nul
  ) else (
    echo Demarrez MySQL dans le panneau XAMPP, puis appuyez sur une touche.
    pause >nul
  )
)
if not exist ".venv\installed.ok" (
  call install.bat auto || exit /b 1
)
call start.bat
