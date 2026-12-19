@echo off
title Transparent Maker - Window Opacity Controller

echo ========================================
echo   Transparent Maker - Window Opacity Controller
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import psutil" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install requirements
        pause
        exit /b 1
    )
)

echo Starting Transparent Maker...
echo.

REM Run the application
python transparent_maker.py

echo.
echo Application closed.
pause