# Builds the frontend and serves the whole app from FastAPI on the LAN.
# Run as: .\scripts\serve-lan.ps1
# Optional: -Port 8000 -BindAddress 0.0.0.0

param(
    [int]$Port = 8000,
    [string]$BindAddress = "0.0.0.0"
)

$ErrorActionPreference = "Stop"

Write-Host "[1/3] Building frontend (this may take 20-40s)..." -ForegroundColor Cyan
Push-Location "$PSScriptRoot\..\frontend"
npm run build
Pop-Location

Write-Host "[2/3] Detecting reachable URLs..." -ForegroundColor Cyan
$hostname = [System.Net.Dns]::GetHostName()
$addresses = Get-NetIPAddress -AddressFamily IPv4 -PrefixOrigin Dhcp,Manual `
    | Where-Object { $_.IPAddress -notmatch '^(127\.|169\.254\.)' } `
    | Select-Object -ExpandProperty IPAddress
Write-Host ""
Write-Host "  Local:    http://127.0.0.1:$Port" -ForegroundColor White
Write-Host "  Hostname: http://${hostname}:$Port" -ForegroundColor White
foreach ($address in $addresses) {
    Write-Host "  Network:  http://${address}:$Port" -ForegroundColor White
}
Write-Host ""
Write-Host "  Tell teammates to use the Hostname or Network URL." -ForegroundColor Yellow
Write-Host "  Note: Windows Firewall may prompt to allow inbound on port $Port." -ForegroundColor Yellow
Write-Host ""

Write-Host "[3/3] Starting backend (single worker, in-memory event bus requires this)..." -ForegroundColor Cyan
Push-Location "$PSScriptRoot\..\backend"
try {
    uv run uvicorn app.main:app --host $BindAddress --port $Port --workers 1
} finally {
    Pop-Location
}
