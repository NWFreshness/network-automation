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

Start the local app (dev mode, frontend hot-reload):

```powershell
.\scripts\start-dev.ps1
```

The app opens at `http://127.0.0.1:5173`.

## LAN Hosting

To serve the app to teammates from your machine on a single port, see `INSTALL.md`. Quick version:

```powershell
.\scripts\open-firewall.ps1   # one-time, run as Administrator
.\scripts\serve-lan.ps1       # builds frontend, serves on 0.0.0.0:8000
```

Teammates open `http://<your-pc-hostname>:8000`.

## Future Enhancements

- **Rate limiting** on `/auth`, `/ai`, and `/inventory/import-csv` to protect against brute-force logins, AI quota burn, and bulk-import abuse. Most likely implementation is `slowapi` middleware with per-IP and per-user limits. Tracked in `ISSUES.md`.
- **Multi-user server deployment** beyond LAN hosting — Postgres, durable job queue (Arq), Redis-backed event bus, SSO/AD auth, audit log, TLS via reverse proxy. See the multi-user roadmap conversation in project notes.
