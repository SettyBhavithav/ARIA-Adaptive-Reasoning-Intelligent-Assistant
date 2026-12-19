@echo off
REM One-time setup for the "Hey Aria" wake word (Vosk). Downloads ~40 MB.
cd /d "%~dp0.."
set "PY=python"
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
"%PY%" -m pip install vosk
"%PY%" scripts\setup_vosk.py
echo.
pause
