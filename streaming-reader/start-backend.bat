@echo off
echo Starting Backend Server...
echo.
cd /d "%~dp0backend"

REM Check if Python is available
py --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8+ first.
    pause
    exit /b 1
)

REM Check if virtual environment exists, if not create one
if not exist "venv" (
    echo Creating virtual environment...
    py -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt -q

echo.
echo ========================================
echo Backend Server is starting...
echo Server will run at: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo ========================================
echo.

REM Start the server
python app.py

pause
