@echo off
echo ========================================
echo   AgroGuard AI Backend - Quick Start
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate
echo.

REM Check if .env exists
if not exist ".env" (
    echo ERROR: .env file not found!
    echo.
    echo Please create .env file with your configuration:
    echo 1. Copy .env.example to .env
    echo 2. Add your GEMINI_API_KEY
    echo.
    echo Example:
    echo   copy .env.example .env
    echo   notepad .env
    echo.
    pause
    exit /b 1
)

REM Install/Update dependencies
echo Installing dependencies...
pip install -r requirements.txt
echo.

REM Start the server
echo ========================================
echo   Starting AgroGuard AI Backend...
echo   Server will run on http://localhost:5000
echo ========================================
echo.
python app.py

pause
