@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"

echo ========================================
echo  potyk-templ-fastapi-vue: project dependencies
echo ========================================
echo.

call :refresh_path

set "FAILED=0"

where uv >nul 2>&1
if errorlevel 1 (
  echo [FAIL] uv not found. Run setup-tools.bat first ^(in a new terminal^).
  set "FAILED=1"
)
where node >nul 2>&1
if errorlevel 1 (
  echo [FAIL] node not found. Run setup-tools.bat first ^(in a new terminal^).
  set "FAILED=1"
)
where npm >nul 2>&1
if errorlevel 1 (
  echo [FAIL] npm not found. Run setup-tools.bat first ^(in a new terminal^).
  set "FAILED=1"
)

if "!FAILED!"=="1" (
  echo.
  pause
  exit /b 1
)

echo [OK] Tools:
uv --version
node --version
call npm --version
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup.ps1"
if errorlevel 1 (
  echo [FAIL] setup.ps1 failed.
  pause
  exit /b 1
)

echo.
echo ========================================
echo  Done
echo ========================================
echo Next:
echo   1. Check paths in backend\.env
echo   2. Run start.bat
echo.
pause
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
