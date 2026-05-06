$ErrorActionPreference = "Stop"

Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\backend'; uv run uvicorn app.main:app --host 127.0.0.1 --port 8000"
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\frontend'; npm run dev -- --host 127.0.0.1"
Start-Sleep -Seconds 3
Start-Process "http://127.0.0.1:5173"
