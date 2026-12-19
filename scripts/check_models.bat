@echo off
REM ARIA - test every AI model + play a voice sample. Keys are never printed.
cd /d "%~dp0.."
set "PY=python"
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
"%PY%" scripts\check_models.py
echo.
pause
