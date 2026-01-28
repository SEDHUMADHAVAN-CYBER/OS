@echo off
echo ========================================
echo  Hardened Container Platform - Frontend
echo ========================================
echo.

cd frontend

echo [1/2] Installing dependencies...
call npm install

echo [2/2] Starting development server...
echo.
echo Frontend will be available at: http://localhost:5173
echo.
echo Press Ctrl+C to stop the server
echo.

npm run dev
