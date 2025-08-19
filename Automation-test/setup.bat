@echo off
echo 🔧 Hybrid-Model Automation Project Setup
echo ================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Run setup script
echo 🚀 Running setup script...
python setup.py

if errorlevel 1 (
    echo.
    echo ❌ Setup failed. Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo 🎉 Setup completed successfully!
echo.
echo 📋 To run the application:
echo 1. Double-click run.bat or
echo 2. Open command prompt and run: python main.py
echo.
pause 