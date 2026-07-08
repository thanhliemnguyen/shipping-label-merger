@echo off
REM ============================================================
REM Build script for Windows - Ghep Nhan Van Chuyen
REM Creates: .exe + .msi installer (via Inno Setup)
REM Run on: Windows only
REM Requires: Python 3.10+, Inno Setup 6 (for .msi/.exe installer)
REM ============================================================

setlocal enabledelayedexpansion

set APP_NAME=GhepNhanVanChuyen
set VERSION=1.0.0

echo ======================================
echo  Building: Ghep Nhan Van Chuyen v%VERSION% (Windows)
echo ======================================

REM Step 1: Create venv
echo.
echo [1/4] Setting up virtual environment...
if not exist "build_venv" (
    python -m venv build_venv
)
call build_venv\Scripts\activate.bat

REM Step 2: Install dependencies
echo [2/4] Installing dependencies...
pip install --quiet Flask Pillow reportlab PyMuPDF pyinstaller

REM Step 3: Build with PyInstaller
echo [3/4] Building executable with PyInstaller...
pyinstaller label_merger.spec --clean --noconfirm

echo.
echo ======================================
echo  BUILD COMPLETE!
echo ======================================
echo.
echo  Executable: dist\%APP_NAME%.exe
echo.
echo  Double-click file .exe de chay ung dung.
echo  Trinh duyet se tu dong mo tai http://localhost:8082
echo.
echo  De tao installer .msi, chay Inno Setup voi file:
echo    installer_windows.iss
echo ======================================

pause
