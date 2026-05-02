@echo off
title SK Voice Cloning - Setup
color 0A

echo ============================================================
echo   SK-SM v2 - Voice Cloning Setup
echo   This will install everything you need. Run this ONCE.
echo ============================================================
echo.

REM --- Step 1: Create Python Virtual Environment ---
echo [1/4] Creating Python virtual environment...
if exist venv (
    echo       venv already exists, skipping.
) else (
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Python not found. Install Python 3.10+ from https://python.org
        pause
        exit /b 1
    )
    echo       venv created successfully.
)
echo.

REM --- Step 2: Install Python Dependencies ---
echo [2/4] Installing Python dependencies (this may take 5-10 minutes)...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt
echo       Dependencies installed.
echo.

REM --- Step 3: Download XTTS v2 Model (auto-download on first use) ---
echo [3/4] Downloading XTTS v2 model (1.8 GB, one-time download)...
echo       The TTS library will auto-download the model on first run.
echo       This happens when you launch the app for the first time.
echo       (If you've used TTS before, it may already be cached.)
echo.

REM --- Step 4: Check Applio ---
echo [4/4] Checking Applio installation...
if exist "C:\Applio\env\python.exe" (
    echo       Applio found at C:\Applio - OK!
) else (
    echo       WARNING: Applio not found at C:\Applio
    echo       You need to install Applio for RVC voice conversion.
    echo.
    echo       Download Applio from: https://github.com/IAHispano/Applio
    echo       Extract it to C:\Applio and run C:\Applio\run-install.bat
    echo.
    echo       Alternatively, set the APPLIO_DIR environment variable
    echo       to your Applio installation path.
)
echo.

REM --- Check model files ---
echo Checking model files...
if exist "models\peter_griffin\Peter_Griffin_e150_s10950.pth" (
    echo       Peter Griffin .pth model - OK!
) else (
    echo       WARNING: Peter Griffin .pth model not found in models\peter_griffin\
    echo       If you cloned with Git LFS, run: git lfs pull
)

if exist "models\peter_griffin\added_IVF1565_Flat_nprobe_1_Peter_Griffin_v2.index" (
    echo       Peter Griffin .index file - OK!
) else (
    echo       WARNING: Peter Griffin .index file not found in models\peter_griffin\
    echo       If you cloned with Git LFS, run: git lfs pull
)
echo.

echo ============================================================
echo   Setup complete! Run "run.bat" to launch the app.
echo ============================================================
pause
