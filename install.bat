@echo off
echo ========================================
echo   VoxForge Pro - Installation Script
echo ========================================
echo.

echo [1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed. Please install Python 3.10 or higher.
    pause
    exit /b 1
)
echo Python found.

echo.
echo [2/4] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

echo.
echo [3/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo [4/4] Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ========================================
echo   Installation Complete!
echo ========================================
echo.
echo To run VoxForge Pro, use:
echo   venv\Scripts\python main.py
echo.
echo Or install in development mode:
echo   pip install -e .
echo   voxforge
echo.
pause
