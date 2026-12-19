<#
.SYNOPSIS
    Launcher script for Transparent Maker - Window Opacity Controller

.DESCRIPTION
    This script checks for Python and required dependencies, then launches the Transparent Maker application.
#>

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Transparent Maker - Window Opacity Controller" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Error "ERROR: Python is not installed or not in PATH"
    Write-Host "Please install Python from https://python.org" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if psutil is installed
try {
    python -c "import psutil" 2>&1 | Out-Null
    Write-Host "Dependencies: OK" -ForegroundColor Green
} catch {
    Write-Host "Installing required packages..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Error "ERROR: Failed to install requirements"
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host ""
Write-Host "Starting Transparent Maker..." -ForegroundColor Cyan
Write-Host ""

# Run the application
python transparent_maker.py

Write-Host ""
Write-Host "Application closed." -ForegroundColor Gray
Read-Host "Press Enter to exit"