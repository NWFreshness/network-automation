$ErrorActionPreference = "Stop"

Write-Host "Installing backend dependencies"
Push-Location "$PSScriptRoot\..\backend"
uv sync
Pop-Location

Write-Host "Installing frontend dependencies"
Push-Location "$PSScriptRoot\..\frontend"
npm install
Pop-Location

Write-Host "Install complete. Run scripts\start-dev.ps1 to launch the app."
