# Network Automation

Local Windows-friendly web app for Cisco IOS network automation with shared Netmiko scripts, per-user TACACS credentials, AI-assisted script creation, and persisted run logs.

## Development Launch

Requirements:

- Python 3.12
- uv
- Node.js 20+
- npm

Install dependencies:

```powershell
.\scripts\install-windows.ps1
```

Start the local app:

```powershell
.\scripts\start-dev.ps1
```

The app opens at `http://127.0.0.1:5173`.
