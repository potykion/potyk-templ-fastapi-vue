$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"

Push-Location $backend
try {
  uv run python -c @"
import json
from pathlib import Path
from template_api.main import app
Path('openapi.json').write_text(
    json.dumps(app.openapi(), ensure_ascii=False, indent=2) + '\n',
    encoding='utf-8',
    newline='\n',
)
print('backend/openapi.json updated')
"@
  Copy-Item "openapi.json" (Join-Path $frontend "openapi.json") -Force
} finally {
  Pop-Location
}

Push-Location $frontend
try {
  npx openapi-ts
} finally {
  Pop-Location
}

Write-Host "OpenAPI client regenerated."
