@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set HF_HUB_OFFLINE=1
".venv\Scripts\python.exe" -X utf8 painel.py
if errorlevel 1 (
  echo Verifique a instalacao com Instalar.cmd.
  pause
)
