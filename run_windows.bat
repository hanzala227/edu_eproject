@echo off
title EduPredict AI - Server Launch
color 0A
echo ==============================================================================
echo             EduPredict AI - Enterprise Predictive Platform
echo ==============================================================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo [NOTICE] Virtual environment not found. Running setup first...
    call setup_windows.bat
)

echo Starting local development server...
echo.
echo Application will be available at: http://localhost:8000/
echo Default Login Credentials:
echo   - Admin:   username: admin        password: password123
echo   - Faculty: username: prof_ahmad   password: password123
echo   - Student: username: student_ali  password: password123
echo   - Analyst: username: analyst_sarah password: password123
echo.
echo Press Ctrl+C in this window anytime to stop the server.
echo.

:: Open browser after 2 seconds delay in background
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://localhost:8000/login/"

:: Start Django server on port 8000 (if port 8000 is occupied, tries 8001)
venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [INFO] Port 8000 might be in use. Trying port 8001...
    start "" cmd /c "timeout /t 2 /nobreak >nul && start http://localhost:8001/login/"
    venv\Scripts\python.exe manage.py runserver 0.0.0.0:8001
)

pause
