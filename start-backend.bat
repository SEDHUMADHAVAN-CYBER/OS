@echo off
echo ========================================
echo  Hardened Container Platform - Backend
echo ========================================
echo.

cd backend

echo [1/3] Activating virtual environment...
call venv\Scripts\activate

echo [2/3] Installing dependencies...
pip install -r requirements.txt

echo [3/3] Starting backend server...
echo.
echo Backend will be available at: http://localhost:8000
echo API Documentation at: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
