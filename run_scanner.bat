@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================
echo    NSE STOCK SCANNER - PRE-MARKET ANALYSIS
echo ================================================
echo.
echo Installing/Updating dependencies...
pip install -q -r requirements.txt
echo.
echo Running Stock Scanner...
python advanced_scanner.py
echo.
pause
