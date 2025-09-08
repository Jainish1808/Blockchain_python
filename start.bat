@echo off
echo Starting Document Vault...

echo.
echo Starting backend server...
cd backend
start "Document Vault Backend" cmd /k "uvicorn app.main:app --reload --port 8000"

echo.
echo Backend started on http://localhost:8000
echo Frontend will be served from the same URL
echo.
echo Opening browser...
timeout /t 3 /nobreak >nul
start http://localhost:8000

echo.
echo Application is running!
echo - Backend API: http://localhost:8000
echo - Frontend: http://localhost:8000
echo - API Docs: http://localhost:8000/docs
echo.
echo Press any key to stop the application...
pause >nul

echo.
echo Stopping application...
taskkill /f /im "cmd.exe" /fi "WINDOWTITLE eq Document Vault Backend*" >nul 2>&1
echo Application stopped.