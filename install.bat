@echo off
echo.
echo ████████████████████████████████████████
echo      RAHUL-CLI INSTALLER v2.0 (Windows)
echo ████████████████████████████████████████
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.8+ first.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b
)

echo [OK] Python found

:: Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt --quiet

:: Create rahul command (optional)
echo.
echo Creating 'rahul' command...

:: Create a batch launcher in the same directory
(
echo @echo off
echo cd /d "%%~dp0"
echo python rahul.py %%*
) > rahul.bat

echo.
echo ████████████████████████████████████████
echo      ✓ RAHUL-CLI INSTALLED SUCCESSFULLY
echo ████████████████████████████████████████
echo.
echo To start Rahul-CLI, run:
echo     python rahul.py
echo.
echo Or double-click: rahul.bat
echo.
pause