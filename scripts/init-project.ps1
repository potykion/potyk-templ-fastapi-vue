param(
  [Parameter(Mandatory = $true)]
  [string]$Name,

  [string]$Title = "",

  [switch]$Force
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function ConvertTo-Slug([string]$value) {
  $slug = $value.Trim().ToLowerInvariant()
  $slug = $slug -replace "[^a-z0-9]+", "-"
  $slug = $slug.Trim("-")
  if (-not $slug) {
    throw "Name must contain latin letters or digits."
  }
  return $slug
}

$slug = ConvertTo-Slug $Name
$base = $slug
if ($base.EndsWith("-web")) {
  $base = $base.Substring(0, $base.Length - 4)
}
if ($base.EndsWith("-app")) {
  $base = $base.Substring(0, $base.Length - 4)
}
if (-not $base) {
  $base = $slug
}

$package = ($base -replace "-", "_")
if (-not $package.EndsWith("_api")) {
  $package = "${package}_api"
}
$project = $package -replace "_", "-"
$prefixBase = ($base -replace "-", "_").ToUpperInvariant()
if ($prefixBase.EndsWith("_API")) {
  $prefixBase = $prefixBase.Substring(0, $prefixBase.Length - 4)
}
$envPrefix = "${prefixBase}_"
$tokenKey = "${prefixBase.ToLowerInvariant()}_auth_token"
$dbFile = "$base.db"
$initScript = "$base-init-db"
$cliScript = "$base-api"
$brand = $base
if (-not $Title) {
  $Title = ($base -split "-" | ForEach-Object {
      if ($_.Length -eq 0) { $_ } else { $_.Substring(0, 1).ToUpperInvariant() + $_.Substring(1) }
    }) -join " "
}
$apiTitle = "$Title API"

$markerPath = Join-Path $root ".template.json"
if (Test-Path $markerPath) {
  $marker = Get-Content $markerPath -Raw -Encoding UTF8 | ConvertFrom-Json
  if ($marker.initialized -eq $true -and -not $Force) {
    throw "Project already initialized as '$($marker.project)'. Pass -Force to rename again."
  }
}

$replacements = [ordered]@{
  "potyk-templ-fastapi-vue" = $slug
  "Potyk Template"         = $Title
  "Template API"           = $apiTitle
  "template_auth_token"    = $tokenKey
  "template-init-db"       = $initScript
  "template-api"           = $cliScript
  "template_api"           = $package
  "template.db"            = $dbFile
  "TEMPLATE_"              = $envPrefix
  "potyk-templ"            = $brand
}

$skipDirs = @(
  ".git",
  "node_modules",
  ".venv",
  "dist",
  "__pycache__",
  ".mypy_cache",
  ".pytest_cache",
  ".ruff_cache"
)
$textExt = @(
  ".md", ".mdc", ".json", ".yml", ".yaml", ".toml", ".txt", ".py", ".ts", ".vue",
  ".css", ".html", ".ini", ".mako", ".example", ".ps1", ".bat", ".gitignore",
  ".gitattributes", ".python-version"
)

Get-ChildItem -Path $root -Recurse -File | ForEach-Object {
  $rel = $_.FullName.Substring($root.Length).TrimStart("\", "/")
  foreach ($dir in $skipDirs) {
    if ($rel -like "$dir\*" -or $rel -like "*/$dir/*" -or $rel -like "*\$dir\*") {
      return
    }
  }
  $name = $_.Name
  $ext = $_.Extension.ToLowerInvariant()
  $isText = $textExt -contains $ext -or $name -in @(".env", ".env.example", ".gitignore", ".gitattributes", "lefthook.yml")
  if (-not $isText) {
    return
  }
  $raw = [System.IO.File]::ReadAllText($_.FullName)
  $updated = $raw
  foreach ($key in $replacements.Keys) {
    $updated = $updated.Replace($key, $replacements[$key])
  }
  if ($updated -ne $raw) {
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText($_.FullName, $updated, $utf8)
  }
}

$oldPkg = Join-Path $root "backend\src\template_api"
$newPkg = Join-Path $root "backend\src\$package"
if ((Test-Path $oldPkg) -and ($oldPkg -ne $newPkg)) {
  if (Test-Path $newPkg) {
    throw "Target package already exists: $newPkg"
  }
  Rename-Item -Path $oldPkg -NewName $package
}

$markerOut = [ordered]@{
  is_template   = $false
  initialized   = $true
  template_id   = "potyk-templ-fastapi-vue"
  project       = $slug
  title         = $Title
  python_package = $package
  env_prefix    = $envPrefix
}
$utf8 = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText(
  $markerPath,
  (($markerOut | ConvertTo-Json) + "`n"),
  $utf8
)

Write-Host "Initialized project:"
Write-Host "  slug:     $slug"
Write-Host "  title:    $Title"
Write-Host "  package:  $package"
Write-Host "  env:      $envPrefix*"
Write-Host "  db:       $dbFile"
Write-Host "Next: powershell -File scripts/setup.ps1"
