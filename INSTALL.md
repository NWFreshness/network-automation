# Installation Guide

## Requirements

- Windows 10 or 11
- Python 3.12
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (Python package manager)
- Node.js 20+ and npm

## Install

1. Clone or extract the project to a local folder.

2. Open PowerShell in the project root and run the install script:

   ```powershell
   .\scripts\install-windows.ps1
   ```

   This installs backend Python dependencies and frontend Node dependencies.

## Start the Application

Run the development launcher:

```powershell
.\scripts\start-dev.ps1
```

This starts three things in sequence:
- FastAPI backend on `http://127.0.0.1:8000`
- Vite frontend dev server on `http://127.0.0.1:5173`
- Your default web browser pointing to the frontend

## First-Time Setup

1. **Create an account** — Click "Create account" on the login screen and choose a username and password.

2. **Configure settings** — Go to **Settings** in the sidebar and enter:
   - Your TACACS username and password (used for SSH to switches)
   - Your preferred AI provider (OpenAI or DeepSeek)
   - The corresponding API key

3. **Add inventory** — Go to **Inventory** and add sites and switches.

4. **Upload or generate scripts** — Go to **Scripts** to upload Python Netmiko scripts, or **AI** to generate drafts from natural language prompts.

5. **Run automation** — Go to **Run**, select a script and targets, set concurrency, and launch.

## Project Structure

```text
backend/          FastAPI backend (Python)
frontend/         React frontend (TypeScript)
scripts/          Windows PowerShell launchers
docs/             Architecture plans and specs
```

## Manual Start (Alternative)

If you prefer to start services manually:

**Backend:**
```powershell
cd backend
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Frontend (in a new terminal):**
```powershell
cd frontend
npm run dev
```

Then open `http://127.0.0.1:5173` in your browser.

## LAN Hosting (serve to teammates from your PC)

Use this when you want colleagues on the same network to reach the app via your machine.
The frontend is built to static files and served by FastAPI on a single port.

**One-time firewall rule** (run PowerShell as Administrator):

```powershell
.\scripts\open-firewall.ps1
```

This opens inbound TCP 8000 on **Domain** and **Private** profiles only — not on Public networks.

**Start the LAN server**:

```powershell
.\scripts\serve-lan.ps1
```

The script builds the frontend, prints every URL teammates can use (hostname + each LAN IP),
then starts uvicorn bound to `0.0.0.0:8000` with a single worker. Tell teammates to open the
hostname URL it prints, e.g. `http://your-pc-name:8000`.

Custom port: `.\scripts\serve-lan.ps1 -Port 9000` (rerun `open-firewall.ps1 -Port 9000` too).

**Known limitations of LAN hosting**:

- **Single point of failure** — if your PC sleeps, reboots, or leaves the network, everyone loses access.
- **HTTP only** — traffic is plaintext on the LAN. Acceptable for a trusted internal subnet, but not long-term.
- **Self-service registration is enabled** — anyone who reaches the URL can create an account. Fine for small trusted teams; revisit before broader rollout.
- **Single uvicorn worker is required** — the in-memory event bus and asyncio orchestrator do not survive multiple workers. Don't change `--workers 1`.
- **SQLite** is fine up to ~5–10 concurrent users. Beyond that, plan to migrate to Postgres (see `ISSUES.md` and the multi-user roadmap).

To prevent your PC from sleeping while serving, in **Settings → System → Power**, set
"When plugged in, turn off my screen after" to **Never** and "When plugged in, PC goes to sleep after" to **Never**.

## Updating

To pull in the latest dependency updates:

```powershell
cd backend
uv sync

cd ..\frontend
npm install
```
