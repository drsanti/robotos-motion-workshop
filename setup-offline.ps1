# Offline Classroom Wheelhouse Helper (Windows PowerShell)
#
# 1) Instructor (while online): download all Windows wheels into .\wheels\ for USB distribution
#      .\setup-offline.ps1 -Pack
#
# 2) Student (100% offline classroom): install from .\wheels\ with zero internet
#      .\setup-offline.ps1
param(
    [switch]$Pack
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir
$WheelsDir = Join-Path $RootDir "wheels"

$Py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }

if ($Pack) {
    Write-Host "[offline-pack] Downloading all Windows wheels into $WheelsDir ..." -ForegroundColor Cyan
    New-Item -ItemType Directory -Force -Path $WheelsDir | Out-Null
    & $Py -m pip download -r requirements.txt -d $WheelsDir
    Write-Host "[offline-pack] Ready! Copy this folder (including wheels\) onto USB drives for students." -ForegroundColor Green
    exit 0
}

if (-not (Test-Path $WheelsDir) -or ((Get-ChildItem $WheelsDir | Measure-Object).Count -eq 0)) {
    Write-Host "[offline-setup] ERROR: $WheelsDir not found or empty." -ForegroundColor Red
    Write-Host "  Run '.\setup-offline.ps1 -Pack' while online first, or run '.\setup.ps1' with internet."
    exit 1
}

Write-Host "[offline-setup] Creating .venv and installing 100% offline from $WheelsDir ..." -ForegroundColor Cyan
& $Py -m venv .venv
$VenvPy = Join-Path $RootDir ".venv\Scripts\python.exe"
& $VenvPy -m pip install --no-index --find-links="$WheelsDir" -r requirements.txt
& $VenvPy doctor.py
Write-Host "[offline-setup] Done! Launch examples with: .\run.ps1" -ForegroundColor Green
