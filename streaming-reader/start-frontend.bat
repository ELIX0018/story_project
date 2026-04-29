@echo off
echo Starting Frontend Server...
echo.
cd /d "%~dp0frontend"

REM Check if Node.js is available
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found. Please install Node.js 16+ first.
    pause
    exit /b 1
)

REM Check if node_modules exists, if not install dependencies
if not exist "node_modules" (
    echo Installing dependencies...
    npm install
)

echo.
echo ========================================
echo Frontend Server is starting...
echo Server will run at: http://localhost:3000
echo ========================================
echo.

REM Start the development server
npm run dev

pause
