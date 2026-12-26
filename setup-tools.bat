@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"

echo ========================================
echo  potyk-templ-fastapi-vue: system tools
echo ========================================
echo.

call :refresh_path

set "NEED_RESTART=0"
set "FAILED=0"

call :ensure_node
call :ensure_uv

call :refresh_path

echo.
echo ========================================
echo  Summary
echo ========================================
where node >nul 2>&1 && (node --version & call npm --version) || (echo [FAIL] node/npm not found & set "FAILED=1")
where uv >nul 2>&1 && (uv --version) || (echo [FAIL] uv not found & set "FAILED=1")

echo.
if "!FAILED!"=="1" (
  echo Something is still missing. Open a NEW terminal and re-run this script,
  echo or install manually: Node.js LTS 22+, uv.
  pause
  exit /b 1
)

if "!NEED_RESTART!"=="1" (
  echo Tools installed. Open a NEW terminal before running setup-deps.bat
  echo so PATH picks up the new binaries.
) else (
  echo All tools already present. Next: setup-deps.bat
)
echo.
pause
exit /b 0

:: ---------- helpers ----------

:refresh_path
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0"
for /f "tokens=2*" %%A in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v Path 2^>nul') do set "PATH=!PATH!;%%B"
for /f "tokens=2*" %%A in ('reg query "HKCU\Environment" /v Path 2^>nul') do set "PATH=!PATH!;%%B"
if exist "%ProgramFiles%\nodejs\node.exe" set "PATH=%ProgramFiles%\nodejs;!PATH!"
if exist "%LocalAppData%\Programs\nodejs\node.exe" set "PATH=%LocalAppData%\Programs\nodejs;!PATH!"
if exist "%UserProfile%\.local\bin\uv.exe" set "PATH=%UserProfile%\.local\bin;!PATH!"
if exist "%LocalAppData%\Microsoft\WinGet\Links" set "PATH=%LocalAppData%\Microsoft\WinGet\Links;!PATH!"
exit /b 0

:ensure_node
set "NEED_NODE=1"
where node >nul 2>&1
if not errorlevel 1 (
  for /f "tokens=1 delims=." %%V in ('node -v 2^>nul') do set "NODE_MAJOR=%%V"
  set "NODE_MAJOR=!NODE_MAJOR:v=!"
  if not "!NODE_MAJOR!"=="" if !NODE_MAJOR! GEQ 22 (
    echo [OK] Node already installed:
    node --version
    call npm --version
    echo.
    exit /b 0
  )
  echo [WARN] Node !NODE_MAJOR! found, need 22+. Upgrading...
)
if "!NEED_NODE!"=="1" if not defined NODE_MAJOR echo [..] Node not found. Installing...

call :winget_install "OpenJS.NodeJS.LTS"
call :refresh_path
where node >nul 2>&1
if errorlevel 1 (
  echo [WARN] winget failed for Node. Trying direct installer...
  call :download_install_node
  call :refresh_path
)
where node >nul 2>&1
if errorlevel 1 (
  echo [FAIL] Could not install Node.js.
  set "FAILED=1"
) else (
  echo [OK] Node installed:
  node --version
  call npm --version
  set "NEED_RESTART=1"
)
echo.
exit /b 0

:ensure_uv
where uv >nul 2>&1
if not errorlevel 1 (
  echo [OK] uv already installed:
  uv --version
  echo.
  exit /b 0
)
echo [..] uv not found. Installing...
call :winget_install "astral-sh.uv"
call :refresh_path
where uv >nul 2>&1
if errorlevel 1 (
  echo [WARN] winget failed for uv. Trying official installer...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
  call :refresh_path
)
where uv >nul 2>&1
if errorlevel 1 (
  echo [FAIL] Could not install uv.
  set "FAILED=1"
) else (
  echo [OK] uv installed:
  uv --version
  set "NEED_RESTART=1"
)
echo.
echo Note: Python 3.14 will be installed automatically by uv in setup-deps.bat
echo.
exit /b 0

:winget_install
set "PKG=%~1"
where winget >nul 2>&1
if errorlevel 1 (
  echo [WARN] winget not available.
  exit /b 1
)
winget install --id "%PKG%" -e --accept-source-agreements --accept-package-agreements --disable-interactivity
exit /b %ERRORLEVEL%

:download_install_node
set "TMP_NODE=%TEMP%\potyk-templ-node-v22.msi"
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$r = Invoke-RestMethod 'https://nodejs.org/dist/index.json';" ^
  "$v = ($r | Where-Object { $_.lts -and $_.version -match '^v22\.' } | Select-Object -First 1).version;" ^
  "if (-not $v) { $v = ($r | Where-Object { $_.lts } | Select-Object -First 1).version };" ^
  "Invoke-WebRequest -Uri ('https://nodejs.org/dist/' + $v + '/node-' + $v + '-x64.msi') -OutFile '%TMP_NODE%'"
if not exist "%TMP_NODE%" exit /b 1
msiexec /i "%TMP_NODE%" /qn /norestart
exit /b %ERRORLEVEL%
