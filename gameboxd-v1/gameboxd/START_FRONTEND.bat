@echo off
echo.
echo  ===========================================
echo   GAMEBOXD - Starting Frontend
echo  ===========================================
echo.

cd /d "%~dp0apps\frontend"

echo [1/2] Installing packages (first time only, takes 2-3 mins)...
call npm install

echo.
echo [2/2] Starting Gameboxd...
echo.
echo  App will open at: http://localhost:3000
echo  Press Ctrl+C to stop
echo.

call npm run dev
