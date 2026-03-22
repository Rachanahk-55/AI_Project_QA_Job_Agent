@echo off
echo =============================================
echo   QA Job Agent - Windows Setup
echo =============================================
echo.

echo [1/4] Checking Python...
python --version
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please download and install Python from https://python.org
    echo Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)

echo.
echo [2/4] Installing required packages...
python -m pip install playwright openpyxl requests --upgrade
if errorlevel 1 (
    echo ERROR: pip install failed. Try running as Administrator.
    pause
    exit /b 1
)

echo.
echo [3/4] Installing Chromium browser for automation...
python -m playwright install chromium
if errorlevel 1 (
    echo ERROR: Playwright browser install failed.
    pause
    exit /b 1
)

echo.
echo [4/4] Setup complete!
echo.
echo =============================================
echo   NEXT STEPS:
echo   1. Open credentials.py and fill in your
echo      LinkedIn, Naukri and Gmail details
echo   2. Double-click run_agent.bat to start
echo =============================================
echo.
pause
