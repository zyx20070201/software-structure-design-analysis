@echo off
setlocal enabledelayedexpansion

set "ROOT_DIR=%~dp0"
if "%ROOT_DIR:~-1%"=="\" set "ROOT_DIR=%ROOT_DIR:~0,-1%"
set "BACKEND_DIR=%ROOT_DIR%\backend"

where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is required. Please install Node.js 18+ first.
  pause
  exit /b 1
)

where npm >nul 2>nul
if errorlevel 1 (
  echo npm is required. Please install npm first.
  pause
  exit /b 1
)

if not exist "%BACKEND_DIR%\.env" (
  echo Missing backend\.env. The runtime package is incomplete.
  pause
  exit /b 1
)

if not exist "%ROOT_DIR%\frontend\dist\index.html" (
  echo Missing frontend\dist\index.html. Please rebuild frontend before starting.
  pause
  exit /b 1
)

echo ==^> Synapse-Link runtime package
echo ==^> Root: %ROOT_DIR%

cd /d "%BACKEND_DIR%"

if not exist "%BACKEND_DIR%\node_modules\.bin\prisma.cmd" (
  echo ==^> Installing backend dependencies...
  call npm install
  if errorlevel 1 (
    echo Backend dependency installation failed.
    pause
    exit /b 1
  )
)

echo ==^> Generating Prisma client...
call npx prisma generate
if errorlevel 1 (
  echo Prisma client generation failed.
  pause
  exit /b 1
)

set "HOST=127.0.0.1"
set "PORT=3001"
set "CORS_ALLOWED_ORIGINS=http://localhost:8080,http://127.0.0.1:8080,http://118.178.121.167:8080"

echo ==^> Starting backend on http://%HOST%:%PORT%
start "Synapse-Link Backend" /D "%BACKEND_DIR%" cmd /k "npm start"

cd /d "%ROOT_DIR%"
set "GATEWAY_HOST=0.0.0.0"
set "GATEWAY_PORT=8080"
set "BACKEND_HOST=127.0.0.1"
set "BACKEND_PORT=3001"

echo ==^> Starting web gateway on http://localhost:%GATEWAY_PORT%
start "Synapse-Link Gateway" /D "%ROOT_DIR%" cmd /k "node scripts\production-gateway.mjs"

echo.
echo Synapse-Link is starting.
echo Open: http://localhost:8080
echo Demo account: demo
echo Demo password: Zyx070201
echo.
echo Two terminal windows have been opened: Backend and Gateway.
echo Close those windows to stop the services.
echo.
pause
