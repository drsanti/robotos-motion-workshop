$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "[robotos-motion-workshop] Setting up Python environment for Windows..." -ForegroundColor Cyan

if (Get-Command uv -ErrorAction SilentlyContinue) {
    Write-Host "[setup] Using uv to create .venv (Python 3.12)..."
    uv venv --python 3.12 .venv
    if ($LASTEXITCODE -ne 0) { uv venv .venv }
    uv pip install --python .venv\Scripts\python.exe -r requirements.txt
} else {
    $py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
    Write-Host "[setup] Creating .venv with $py..."
    & $py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}

Write-Host ""
Write-Host "[setup] Running pre-flight diagnostics (doctor.py)..." -ForegroundColor Cyan
.\.venv\Scripts\python.exe doctor.py

Write-Host ""
Write-Host "Setup complete! Activate the environment before running labs:" -ForegroundColor Green
Write-Host "  .\.venv\Scripts\Activate.ps1"
