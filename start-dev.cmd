@echo off
setlocal
set "COOLOPS_ROOT=%~dp0"
if not exist "%COOLOPS_ROOT%.venv\Scripts\python.exe" (
  echo Missing Python environment. From the project root run: python -m venv .venv
  exit /b 1
)
"%COOLOPS_ROOT%.venv\Scripts\python.exe" -c "import fastapi,uvicorn,pandas,pyarrow" >nul 2>&1
if errorlevel 1 (
  echo Missing Python dependencies. Run: .venv\Scripts\python.exe -m pip install -r requirements.txt
  exit /b 1
)
if not exist "%COOLOPS_ROOT%frontend\node_modules\vite\bin\vite.js" (
  echo Missing frontend dependencies. Run: cd frontend ^&^& npm.cmd install
  exit /b 1
)
if not exist "%COOLOPS_ROOT%data\processed\hourly.parquet" (
  echo Missing processed data. Run: .venv\Scripts\python.exe scripts\preprocess_dataset.py
  exit /b 1
)
start "CoolOps API" /D "%COOLOPS_ROOT%" cmd /k ""%COOLOPS_ROOT%.venv\Scripts\python.exe" -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001"
start "CoolOps frontend" /D "%COOLOPS_ROOT%frontend" cmd /k "node_modules\.bin\vite.cmd --host 127.0.0.1 --port 5173"
echo Backend: http://127.0.0.1:8001/api/health
echo Frontend: http://127.0.0.1:5173
echo To stop, press Ctrl+C in both CoolOps windows and close them.
endlocal
