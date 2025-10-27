@echo off
echo ================================================
echo   Secure Login System - GUI Application
echo ================================================
echo.
echo Starting the application...
echo.

python gui_login.py

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start the application.
    echo.
    echo Please ensure:
    echo 1. Python is installed and in your PATH
    echo 2. Required packages are installed:
    echo    pip install argon2-cffi cryptography
    echo.
    pause
)
