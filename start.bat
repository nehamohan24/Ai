@echo off
REM Quick start script for AI Doc Command Center
REM Starts both backend and frontend automatically

setlocal enabledelayedexpansion

REM Get the script directory
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

echo.
echo ════════════════════════════════════════════════════════════════
echo   AI Documentation Command Center - Quick Start
echo ════════════════════════════════════════════════════════════════
echo.

REM Check if venv exists
if not exist venv (
    echo [1/4] Creating Python virtual environment...
    python -m venv venv
    if !errorlevel! neq 0 (
        echo ERROR: Failed to create virtual environment
        echo Make sure Python 3.9+ is installed and added to PATH
        pause
        exit /b 1
    )
)

REM Activate venv
echo [2/4] Activating Python environment...
call venv\Scripts\activate.bat

REM Install backend dependencies
echo [3/4] Installing backend dependencies...
pip install -q -r requirements.txt
if !errorlevel! neq 0 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)

REM Install frontend dependencies
cd frontend
if not exist node_modules (
    echo [4/4] Installing frontend dependencies...
    call npm install -q
    if !errorlevel! neq 0 (
        echo ERROR: Failed to install Node dependencies
        echo Make sure Node.js 18+ is installed
        pause
        exit /b 1
    )
) else (
    echo [4/4] Node dependencies already installed
)
cd ..

echo.
echo ════════════════════════════════════════════════════════════════
echo   Ready to start!
echo ════════════════════════════════════════════════════════════════
echo.
echo Opening terminals...
echo.
echo Terminal 1: Backend (FastAPI on http://localhost:8000)
echo Terminal 2: Frontend (Vite on http://localhost:5173)
echo.
echo Press any key to continue...
pause > nul

REM Start backend in new terminal
echo Starting backend...
start "AI Doc - Backend" cmd /k "cd /d "%SCRIPT_DIR%" && call venv\Scripts\activate.bat && python main.py"

REM Wait a moment for backend to start
timeout /t 2 /nobreak

REM Start frontend in new terminal
echo Starting frontend...
start "AI Doc - Frontend" cmd /k "cd /d "%SCRIPT_DIR%frontend" && npm run dev"

echo.
echo ════════════════════════════════════════════════════════════════
echo   Terminals started! 
echo ════════════════════════════════════════════════════════════════
echo.
echo Backend will be available at:  http://localhost:8000
echo Frontend will be available at: http://localhost:5173
echo.
echo Monitor the terminals for any errors during startup.
echo.
