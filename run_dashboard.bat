@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================
echo    NSE STOCK SCANNER - WEB DASHBOARD
echo ================================================
echo.
echo Installing/Updating dependencies...
pip install -q -r requirements.txt
echo.
echo Starting Web Dashboard...
echo.
echo ================================================
echo   Dashboard will open at: http://localhost:5000
echo   Press CTRL+C to stop the server
echo ================================================
echo.
python app.py
echo.
pause
