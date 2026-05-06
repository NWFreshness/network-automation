# Opens an inbound Windows Firewall rule for the LAN-served app.
# Must run as Administrator. Scoped to private/domain profiles only -- not exposed
# to "Public" networks (e.g. coffee shops).
# Run as: .\scripts\open-firewall.ps1
# Optional: -Port 8000 -RuleName "Network Automation Console"

param(
    [int]$Port = 8000,
    [string]$RuleName = "Network Automation Console"
)

$ErrorActionPreference = "Stop"

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Error "This script must be run as Administrator (right-click PowerShell -> Run as administrator)."
    exit 1
}

$existing = Get-NetFirewallRule -DisplayName $RuleName -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "Removing existing rule '$RuleName'..." -ForegroundColor Yellow
    Remove-NetFirewallRule -DisplayName $RuleName
}

New-NetFirewallRule `
    -DisplayName $RuleName `
    -Direction Inbound `
    -Protocol TCP `
    -LocalPort $Port `
    -Action Allow `
    -Profile Domain,Private `
    -Description "Allows LAN access to the Network Automation Console on port $Port." | Out-Null

Write-Host "Firewall rule '$RuleName' created. Inbound TCP port $Port is now allowed on Domain and Private networks." -ForegroundColor Green
Write-Host "To remove later: Remove-NetFirewallRule -DisplayName '$RuleName'"
