# Devil's Advocate Installer for Windows (PowerShell)
$ErrorActionPreference = "Stop"

Write-Host "Setting up Devil's Advocate..." -ForegroundColor Cyan

# 1. Check Python installation
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Error "Python 3 is required but was not found in your PATH."
    Exit 1
}

# Get python version
$pyVersion = python --version
Write-Host "Found $pyVersion" -ForegroundColor Green

# 2. Install dependencies
Write-Host "Installing dependencies from requirements.txt..." -ForegroundColor Cyan
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 3. Create config directory
$configDir = Join-Path $HOME ".config\devils-advocate"
if (-not (Test-Path $configDir)) {
    New-Item -ItemType Directory -Path $configDir -Force | Out-Null
    Write-Host "Created configuration directory at $configDir" -ForegroundColor Green
}

# 4. Set up helper functions
$binDir = Join-Path $configDir "bin"
if (-not (Test-Path $binDir)) {
    New-Item -ItemType Directory -Path $binDir -Force | Out-Null
}

$scriptPath = Resolve-Path "scripts\advocate.py"
$batchContent = "@echo off`r`npython `"$scriptPath`" %*"
$batchFile = Join-Path $binDir "advocate.bat"
Set-Content -Path $batchFile -Value $batchContent

Write-Host ""
Write-Host "Setup complete!" -ForegroundColor Green
Write-Host "You can run the tool using: python scripts/advocate.py setup" -ForegroundColor Yellow
Write-Host "To make the command globally available, add the following directory to your PATH environment variable:" -ForegroundColor Cyan
Write-Host "  $binDir" -ForegroundColor Cyan
