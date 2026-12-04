@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Installation de KINETRA ===
set "PY=py -3"
%PY% --version >nul 2>&1 || set "PY=python"
%PY% -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1 || (
  echo ERREUR : Python 3.10 ou plus recent est requis. Installez-le depuis python.org en cochant "Add python.exe to PATH".
  goto :fail
)
if not exist ".venv\Scripts\python.exe" (
  echo Creation de l'environnement virtuel...
  %PY% -m venv .venv || goto :fail
)
call ".venv\Scripts\activate.bat"
echo Installation des dependances...
python -m pip install -r requirements.txt || (echo ERREUR : verifiez votre connexion Internet. & goto :fail)
python check.py --env || goto :fail
echo Initialisation de la base "sport"...
python seed.py || goto :fail
echo Recuperation des photos des produits...
python fetch_images.py || echo Photos non recuperees : voir README, section Photos.
echo.
echo ok> ".venv\installed.ok"
echo Installation terminee.
if not "%~1"=="auto" pause
exit /b 0
:fail
echo.
echo Installation interrompue. Lisez le message ci-dessus.
pause
exit /b 1
