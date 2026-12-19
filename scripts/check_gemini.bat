@echo off
cd /d "%~dp0.."
set "PY=python"
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
"%PY%" scripts\check_gemini.py
echo.
pause
