@echo off
echo =============================================
echo   QA Job Agent - Starting...
echo =============================================
echo.
cd /d "%~dp0"
python run.py
echo.
pause
