@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title JobShield AI - Opportunity Verification System

echo ========================================================
echo             JOBSHIELD AI - STARTING
echo ========================================================
echo.

where python >nul 2>&1
if errorlevel 1 (
  echo ERROR: Python was not found in PATH.
  echo Install Python 3.10+ and reopen this window.
  pause
  exit /b 1
)
where npm >nul 2>&1
if errorlevel 1 (
  echo ERROR: npm was not found in PATH.
  echo Install Node.js LTS and reopen this window.
  pause
  exit /b 1
)

if not exist "backend\venv\Scripts\python.exe" (
  echo Creating backend virtual environment...
  python -m venv backend\venv
  if errorlevel 1 goto :error
)

set PYTHON=backend\venv\Scripts\python.exe
set PIP=backend\venv\Scripts\pip.exe

echo Installing/verifying backend packages...
%PIP% install -r backend\requirements.txt
if errorlevel 1 goto :error

if not exist "backend\model\fraud_model.pkl" (
  echo ML model missing. Training model...
  %PYTHON% backend\train_model.py
  if errorlevel 1 goto :error
)
if not exist "backend\model\vectorizer.pkl" (
  echo Vectorizer missing. Training model...
  %PYTHON% backend\train_model.py
  if errorlevel 1 goto :error
)

echo Checking ML artifacts...
%PYTHON% -c "from predictor import load_artifacts; m,v=load_artifacts(); print('ML model: AVAILABLE' if m is not None and v is not None else 'ML model: UNAVAILABLE')"
if errorlevel 1 goto :error

if not exist "frontend\node_modules" (
  echo Installing frontend packages...
  cd frontend
  call npm install
  if errorlevel 1 goto :error
  cd ..
)

echo Starting backend...
start "JobShield AI Backend" cmd /k "cd /d "%~dp0backend" && venv\Scripts\python.exe app.py"

echo Waiting for backend...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ok=$false; for($i=0;$i -lt 30;$i++){try{$r=Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5000/api/health -TimeoutSec 2; if($r.StatusCode -eq 200){$ok=$true;break}}catch{}; Start-Sleep -Seconds 1}; if(-not $ok){exit 1}"
if errorlevel 1 (
  echo ERROR: Backend did not become ready.
  echo Check the JobShield AI Backend window for the error.
  pause
  exit /b 1
)

echo Backend is ready.
echo Starting frontend...
start "JobShield AI Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

timeout /t 3 >nul
start http://localhost:5173
exit /b 0

:error
echo.
echo Project startup failed. Read the error above.
pause
exit /b 1
