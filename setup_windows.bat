@echo off
title EduPredict AI - Universal Windows Setup
color 0B
echo ==============================================================================
echo             EduPredict AI - Enterprise Analytics Platform Setup
echo ==============================================================================
echo.

:: 1. Check Python installation
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    where py >nul 2>nul
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Python is not installed or not in PATH!
        echo Please download Python (3.10, 3.11, or 3.12) from https://www.python.org/
        echo Make sure to check "Add Python to PATH" during installation.
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=py
    )
) else (
    set PYTHON_CMD=python
)

echo [1/5] Detected Python:
%PYTHON_CMD% --version
echo.

:: 2. Setup Virtual Environment
if not exist "venv" (
    echo [2/5] Creating isolated virtual environment (venv)...
    %PYTHON_CMD% -m venv venv
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to create virtualenv.
        pause
        exit /b 1
    )
) else (
    echo [2/5] Virtual environment (venv) already exists.
)

:: 3. Upgrade pip & Install Wheel
echo.
echo [3/5] Upgrading pip to ensure pre-compiled binary wheel support...
venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
echo.

:: 4. Install Requirements with Binary Wheels
echo [4/5] Installing core dependencies (Pandas, Scikit-Learn, Django, PyMongo)...
echo Preferring pre-built binary wheels so Microsoft C++ compiler is NOT required...
venv\Scripts\pip.exe install -r requirements.txt --prefer-binary
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [RETRY] Attempting fallback binary installation...
    venv\Scripts\pip.exe install --only-binary :all: pandas numpy scipy scikit-learn
    venv\Scripts\pip.exe install -r requirements.txt
)

:: 5. Prepare Environment File
echo.
if not exist ".env" (
    echo [5/5] Generating local .env configuration...
    copy .env.example .env >nul
) else (
    echo [5/5] Configuration file .env exists.
)

echo.
echo Running initial Django migrations...
venv\Scripts\python.exe manage.py migrate

echo.
echo ==============================================================================
echo [SUCCESS] Setup completed successfully!
echo You can now run the project anytime by double-clicking "run_windows.bat".
echo ==============================================================================
echo.
pause
