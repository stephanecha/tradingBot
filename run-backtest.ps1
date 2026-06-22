# Lance le backtest (donnees IG par defaut)
param(
    [ValidateSet("ig", "csv")]
    [string]$Source = "ig",
    [string]$Csv = "",
    [string]$ExportTrades = ""
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Error "Environnement absent. Executez d'abord: .\setup.ps1"
}

$cmdArgs = @("-m", "trading_bot.backtest.main", "--source", $Source)
if ($Csv) { $cmdArgs += @("--csv", $Csv) }
if ($ExportTrades) { $cmdArgs += @("--export-trades", $ExportTrades) }

& .\.venv\Scripts\python.exe @cmdArgs
