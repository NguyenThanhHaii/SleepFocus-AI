<#
.SYNOPSIS
    Stage 0 setup helper for SleepFocus-AI.

.DESCRIPTION
    Creates the Conda environment, registers the notebook kernel, and validates the project structure.
    Run this script from the project root in PowerShell.
#>

param(
    [switch]$SkipCondaCreate,
    [switch]$SkipKernelInstall
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host "[SleepFocus-AI] $Message" -ForegroundColor Cyan
}

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Step "Checking project root: $ProjectRoot"

if (-not (Test-Path "environment.yml")) {
    throw "environment.yml not found. Run this script from the SleepFocus-AI root folder."
}

if (-not $SkipCondaCreate) {
    Write-Step "Creating or updating Conda environment: sleepfocus-ai"
    conda env update -f environment.yml --prune
}

Write-Step "Activating environment for validation"
conda run -n sleepfocus-ai python --version

if (-not $SkipKernelInstall) {
    Write-Step "Registering Jupyter kernel"
    conda run -n sleepfocus-ai python -m ipykernel install --user --name sleepfocus-ai --display-name "Python (sleepfocus-ai)"
}

Write-Step "Running Stage 0 validation"
conda run -n sleepfocus-ai python scripts/validate_stage0.py

Write-Step "Stage 0 setup completed successfully."
