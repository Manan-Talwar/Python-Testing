@echo off
echo 🚀 Starting Hybrid-Model Automation Project...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

REM Check if main.py exists
if not exist "main.py" (
    echo ❌ main.py not found. Please run setup.bat first.
    pause
    exit /b 1
)

REM Run the application
echo ✅ Starting application...
python main.py

if errorlevel 1 (
    echo.
    echo ❌ Application exited with an error.
    echo Check the logs directory for more information.
    pause
    exit /b 1
)

echo.
echo 👋 Application completed successfully!
pause 