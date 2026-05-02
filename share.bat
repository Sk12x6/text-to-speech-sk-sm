@echo off
title SK Voice Cloning - Share with Friends
color 0A

echo ============================================
echo   SK Voice Cloning - Share with Friends
echo ============================================
echo.

REM Check if Streamlit is already running
netstat -ano | findstr :8501 >nul 2>&1
if %errorlevel% neq 0 (
    echo Starting Streamlit app in background...
    start "Streamlit" /min cmd /c "cd /d %~dp0 && call venv\Scripts\activate && streamlit run app.py"
    echo Waiting for app to start...
    timeout /t 5 /nobreak >nul
) else (
    echo Streamlit app already running on port 8501.
)

echo.
echo Starting ngrok tunnel...
echo.
echo ============================================
echo  Your friends link will appear below.
echo  Share the https://....ngrok-free.app URL!
echo  Press Ctrl+C here to STOP sharing.
echo ============================================
echo.

ngrok http 8501 --log=stdout

echo.
echo Sharing stopped. Your link is now dead.
pause
