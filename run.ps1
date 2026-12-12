$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Py = Join-Path $RootDir ".venv\Scripts\python.exe"

if (-not (Test-Path $Py)) {
    Write-Host "Virtual environment not found. Run .\setup.ps1 first." -ForegroundColor Yellow
    exit 1
}

& $Py (Join-Path $RootDir "run.py") @args
exit $LASTEXITCODE
