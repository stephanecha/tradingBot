# Installe l'environnement et les dependances du projet
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creation du venv..."
    python -m venv .venv
}

Write-Host "Installation des dependances..."
& .\.venv\Scripts\python.exe -m pip install -U pip -q
& .\.venv\Scripts\python.exe -m pip install -e ".[dev]" -q
& .\.venv\Scripts\python.exe -m pip install "trading-ig[munch,pandas]" -q

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host 'Fichier .env cree depuis .env.example - renseignez vos identifiants IG.'
}

Write-Host 'Pret. Lancez: .\run.ps1 ou .\run-backtest.ps1'
