@echo off
REM Start ARIA (voice assistant)
cd /d "%~dp0"
set "PY=python"
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
"%PY%" aria.py
echo.
pause
