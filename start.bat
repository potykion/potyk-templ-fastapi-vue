@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"

call :refresh_path

set "BACKEND_PORT=8000"
set "FRONTEND_PORT=5173"
set "FRONTEND_URL=http://127.0.0.1:%FRONTEND_PORT%/"
set "API_MODULE=template_api.main:app"
set "APP_LABEL=potyk-templ"

where uv >nul 2>&1
if errorlevel 1 (
  echo [%APP_LABEL%] uv not found. Run setup-tools.bat then open a NEW terminal.
  pause
  exit /b 1
)
where npm >nul 2>&1
if errorlevel 1 (
  echo [%APP_LABEL%] npm not found. Run setup-tools.bat then open a NEW terminal.
  pause
  exit /b 1
)

echo [%APP_LABEL%] Syncing backend dependencies (uv sync)...
pushd backend
uv sync
if errorlevel 1 (
  echo [FAIL] uv sync failed.
  popd
  pause
  exit /b 1
)
popd
echo.

echo [%APP_LABEL%] Installing frontend dependencies (npm ci)...
pushd frontend
call npm ci
if errorlevel 1 (
  echo [FAIL] npm ci failed.
  popd
  pause
  exit /b 1
)
popd
echo.

echo [%APP_LABEL%] Starting backend on :%BACKEND_PORT% ...
start "%APP_LABEL%-backend" cmd /k "cd /d "%~dp0backend" && uv run uvicorn %API_MODULE% --reload --host 127.0.0.1 --port %BACKEND_PORT%"

echo [%APP_LABEL%] Starting frontend on :%FRONTEND_PORT% ...
start "%APP_LABEL%-frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev -- --host 127.0.0.1 --port %FRONTEND_PORT%"

echo [%APP_LABEL%] Waiting for frontend...
powershell -NoProfile -Command ^
  "$url='%FRONTEND_URL%';" ^
  "for ($i=0; $i -lt 60; $i++) {" ^
  "  try { $r = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 2; if ($r.StatusCode -ge 200) { exit 0 } } catch {}" ^
  "  Start-Sleep -Milliseconds 500" ^
  "}; exit 1"

if errorlevel 1 (
  echo [%APP_LABEL%] Frontend did not become ready in time. Opening browser anyway...
)

start "" "%FRONTEND_URL%"
echo [%APP_LABEL%] Ready: %FRONTEND_URL%
endlocal
exit /b 0

:refresh_path
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0"
for /f "tokens=2*" %%A in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v Path 2^>nul') do set "PATH=!PATH!;%%B"
for /f "tokens=2*" %%A in ('reg query "HKCU\Environment" /v Path 2^>nul') do set "PATH=!PATH!;%%B"
if exist "%ProgramFiles%\nodejs\node.exe" set "PATH=%ProgramFiles%\nodejs;!PATH!"
if exist "%LocalAppData%\Programs\nodejs\node.exe" set "PATH=%LocalAppData%\Programs\nodejs;!PATH!"
if exist "%UserProfile%\.local\bin\uv.exe" set "PATH=%UserProfile%\.local\bin;!PATH!"
if exist "%LocalAppData%\Microsoft\WinGet\Links" set "PATH=%LocalAppData%\Microsoft\WinGet\Links;!PATH!"
exit /b 0
