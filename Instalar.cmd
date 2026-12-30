@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
if exist ".venv\Scripts\python.exe" goto pacotes
py -3.12 -m venv .venv
if errorlevel 1 goto falha
:pacotes
".venv\Scripts\python.exe" -m pip install --only-binary=:all: -r requirements.txt
if errorlevel 1 goto falha
".venv\Scripts\python.exe" -X utf8 preparar.py base
if errorlevel 1 goto falha
echo Instalacao concluida. Abra Legendas.cmd.
pause
exit /b 0
:falha
echo Confira a internet, o Python 3.12 x64 e o Visual C++ Redistributable x64.
pause
exit /b 1
