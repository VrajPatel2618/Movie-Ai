@echo off
title Boss Advicer
color 0A

echo.
echo  ============================================
echo   🎬  Boss Advicer
echo  ============================================
echo.
echo  Starting Flask server, please wait...
echo.

:: Change to the project folder (works when double-clicked from anywhere)
cd /d "%~dp0"

:: Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

:: Kill any existing process on port 5000 (optional cleanup)
for /f "tokens=5" %%a in ('netstat -aon 2^>nul ^| findstr ":5000"') do (
    taskkill /f /pid %%a >nul 2>&1
)

:: Start Flask in background
start "BossAdvicer-Server" /B cmd /C ".venv\Scripts\python app.py"

:: Wait for Flask to start
echo  Waiting for server to start...
timeout /t 3 /nobreak >nul

:: Open browser automatically
echo  Opening browser at http://localhost:5000
start "" "http://localhost:5000"

echo.
echo  ✅  Boss Advicer is running at http://localhost:5000
echo  ✅  Close this window to stop the server.
echo.

:: Keep window open; closing it does NOT stop Flask (it's backgrounded)
:: Press any key to EXIT (and kill the server)
echo  Press any key to STOP the server and exit...
pause >nul

:: Kill Flask on exit
for /f "tokens=5" %%a in ('netstat -aon 2^>nul ^| findstr ":5000"') do (
    taskkill /f /pid %%a >nul 2>&1
)
echo  Server stopped. Goodbye!
timeout /t 1 /nobreak >nul
