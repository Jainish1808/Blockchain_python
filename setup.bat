@echo off
echo Setting up Document Vault...

echo.
echo Installing frontend dependencies...
cd frontend
call npm install
if %errorlevel% neq 0 (
    echo Failed to install frontend dependencies
    pause
    exit /b 1
)

echo.
echo Building frontend...
call npm run build
if %errorlevel% neq 0 (
    echo Failed to build frontend
    pause
    exit /b 1
)

cd ..

echo.
echo Installing backend dependencies...
cd backend
pip install fastapi uvicorn python-multipart web3 python-dotenv pyjwt cryptography google-generativeai
if %errorlevel% neq 0 (
    echo Failed to install backend dependencies
    pause
    exit /b 1
)

cd ..

echo.
echo Setup complete!
echo.
echo To start the application:
echo 1. Make sure Ganache is running on port 7545
echo 2. Run: start.bat
echo.
pause