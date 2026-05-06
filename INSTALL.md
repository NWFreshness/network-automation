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

## Updating

To pull in the latest dependency updates:

```powershell
cd backend
uv sync

cd ..\frontend
npm install
```
