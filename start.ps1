# Quick start script for AI Doc Command Center (PowerShell)
# Starts both backend and frontend automatically

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host ""
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  AI Documentation Command Center - Quick Start" -ForegroundColor Cyan
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

try {
    # Check if venv exists
    if (-not (Test-Path "venv")) {
        Write-Host "[1/4] Creating Python virtual environment..." -ForegroundColor Yellow
        python -m venv venv
        if ($LASTEXITCODE -ne 0) {
            throw "Failed to create virtual environment. Make sure Python 3.9+ is installed."
        }
    }

    # Activate venv
    Write-Host "[2/4] Activating Python environment..." -ForegroundColor Yellow
    & ".\venv\Scripts\Activate.ps1"

    # Install backend dependencies
    Write-Host "[3/4] Installing backend dependencies..." -ForegroundColor Yellow
    pip install -q -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to install Python dependencies"
    }

    # Install frontend dependencies
    Push-Location frontend
    if (-not (Test-Path "node_modules")) {
        Write-Host "[4/4] Installing frontend dependencies..." -ForegroundColor Yellow
        npm install -q
        if ($LASTEXITCODE -ne 0) {
            throw "Failed to install Node dependencies. Make sure Node.js 18+ is installed."
        }
    } else {
        Write-Host "[4/4] Node dependencies already installed" -ForegroundColor Green
    }
    Pop-Location

    Write-Host ""
    Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host "  Ready to start!" -ForegroundColor Cyan
    Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Opening terminals..." -ForegroundColor Green
    Write-Host ""
    Write-Host "Terminal 1: Backend (FastAPI on http://localhost:8000)" -ForegroundColor Cyan
    Write-Host "Terminal 2: Frontend (Vite on http://localhost:5173)" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Press any key to continue..." -ForegroundColor Yellow
    $null = Read-Host

    # Start backend in new terminal
    Write-Host "Starting backend..." -ForegroundColor Green
    $backendCmd = "cd '$ScriptDir'; & '.\venv\Scripts\Activate.ps1'; python main.py"
    Start-Process PowerShell -ArgumentList "-NoExit", "-Command", $backendCmd -WindowName "AI Doc - Backend"

    # Wait for backend to start
    Start-Sleep -Seconds 2

    # Start frontend in new terminal
    Write-Host "Starting frontend..." -ForegroundColor Green
    $frontendCmd = "cd '$ScriptDir\frontend'; npm run dev"
    Start-Process PowerShell -ArgumentList "-NoExit", "-Command", $frontendCmd -WindowName "AI Doc - Frontend"

    Write-Host ""
    Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host "  Terminals started!" -ForegroundColor Cyan
    Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Backend will be available at:  http://localhost:8000" -ForegroundColor Green
    Write-Host "Frontend will be available at: http://localhost:5173" -ForegroundColor Green
    Write-Host ""
    Write-Host "Monitor the terminals for any errors during startup." -ForegroundColor Yellow
    Write-Host ""

} catch {
    Write-Host ""
    Write-Host "ERROR: $_" -ForegroundColor Red
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}
