@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=C:\Users\mengx\.workbuddy\binaries\python\versions\3.13.12\python.exe
if not exist "%PY%" set PY=python
"%PY%" setup_secrets.py
echo.
pause
