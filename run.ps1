# Lance le bot de trading live
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Error "Environnement absent. Executez d'abord: .\setup.ps1"
}

& .\.venv\Scripts\python.exe -m trading_bot.main
