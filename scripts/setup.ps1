$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Refresh-Path {
  $machine = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
  $user = [System.Environment]::GetEnvironmentVariable("Path", "User")
  $env:Path = "$machine;$user"
  $uvBin = Join-Path $env:USERPROFILE ".local\bin"
  if (Test-Path $uvBin) {
    $env:Path = "$uvBin;$env:Path"
  }
}

Refresh-Path

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
  throw "uv not found. Run setup-tools.bat first, then open a new terminal."
}
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
  throw "npm not found. Run setup-tools.bat first, then open a new terminal."
}

Write-Host "Backend: Python 3.14 + uv sync"
Push-Location (Join-Path $root "backend")
try {
  uv python install 3.14
  uv sync --all-groups
  $envExample = Join-Path (Get-Location) ".env.example"
  $envFile = Join-Path (Get-Location) ".env"
  if (-not (Test-Path $envFile) -and (Test-Path $envExample)) {
    Copy-Item $envExample $envFile
    Write-Host "Created backend/.env from .env.example"
  }
  $initName = "template-init-db"
  $pyproject = Get-Content ".\pyproject.toml" -Raw
  if ($pyproject -match '(?m)^([A-Za-z0-9_-]+-init-db)\s*=') {
    $initName = $Matches[1]
  }
  uv run $initName
} finally {
  Pop-Location
}

Write-Host "Frontend: npm ci"
Push-Location (Join-Path $root "frontend")
try {
  if (Test-Path ".\package-lock.json") {
    npm ci
  } else {
    npm install
  }
} finally {
  Pop-Location
}

Write-Host "Setup complete. Next: start.bat or run backend + frontend separately."
