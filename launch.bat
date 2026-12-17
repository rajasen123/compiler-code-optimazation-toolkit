@echo off
setlocal
title TAC Optimizer - Python Web App

cd /d "%~dp0"

echo ==========================================
echo          TAC OPTIMIZER LAUNCHER
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python was not found.
    echo Install Python 3.10 or newer and enable "Add Python to PATH".
    echo.
    pause
    exit /b 1
)

echo Starting the Python TAC Optimizer server...
echo The browser will open at http://127.0.0.1:8000
echo Keep this window open while using the website.
echo Press Ctrl+C here to stop the server.
echo.

start "" http://127.0.0.1:8000
python server.py

echo.
echo TAC Optimizer server has stopped.
pause
endlocal
