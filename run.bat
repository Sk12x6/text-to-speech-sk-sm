@echo off
title SK Voice Cloning
color 0A

echo ============================================
echo   SK Voice Cloning - Launching App
echo ============================================
echo.

if not exist venv (
    echo ERROR: Virtual environment not found.
    echo Run "setup.bat" first!
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
streamlit run app.py

pause
