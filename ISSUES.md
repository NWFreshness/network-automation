# Project Issues & Fixes

Tracking the issues identified during the 2026-05-06 project evaluation and their completion status.

## Critical

- [x] **Wire script execution into `create_run`** — runs were stuck in `queued` because nothing called `execute_script_for_device`. Added `services/run_orchestrator.py` and `asyncio.create_task` in `api/runs.py`.
- [x] **Sandbox `exec()` of user scripts** — replaced in-process `exec` with subprocess execution via `services/runner_worker.py` and `execute_script_in_subprocess`.
- [x] **Add CORS middleware** — `CORSMiddleware` registered in `main.py`, origins configurable via `CORS_ORIGINS` env var.
- [x] **Build `RunLauncher` and `RunHistory` frontend** — script/target picker, concurrency, JSON variables, live SSE stream via `fetch` + `ReadableStream`, results table.

## High

- [x] **Multi-user isolation on `/runs`** — `list_runs`, `run_events`, `run_results` now filter/check `current_user.id`. (Fixed alongside critical #1.)
- [x] **Replace XOR encryption fallback** — `core/secret_store.py` now uses `cryptography.Fernet` keyed off `NETWORK_AUTOMATION_SECRET_KEY` for non-Windows; raises if unset.
- [x] **Run event bus queue cleanup** — `services/run_events.py` now bounds queues at 256 messages, drops on overflow, and prunes empty `run_id` entries on unsubscribe.
- [x] **Script storage path traversal** — `services/script_storage.py` validates filename against `^[0-9a-f]{32}\.py$` before reading.

## Medium

- [x] **JWT secret default** — `core/config.py` no longer ships an insecure default. Uses `JWT_SECRET` if set, otherwise generates a per-process random secret and prints a stderr warning.
- [x] **Inventory CSV import duplicate protection** — `api/inventory.py` `import_csv` skips switches that already exist (`site_id` + `name`) and reports them in the response `errors` field.
- [x] **AI provider error envelope** — `api/ai.py` catches `httpx.HTTPStatusError` / `httpx.HTTPError` and returns a 502 with provider name and truncated detail.
- [x] **Frontend error envelope** — `api/client.ts` parses FastAPI `{detail}` JSON (string and validation-list shapes) before falling back to raw text.
- [x] **Host/IP validation** — `schemas/inventory.py` `SwitchCreate.host` enforces a hostname/IPv4-octet regex.
- [x] **Test coverage** — added `test_runs_api.py` (4 tests: TACACS guard, target guard, full orchestration, multi-user isolation) and `test_validation.py` (4 tests: host regex accept/reject, CSV duplicate skip, path-traversal rejection). Suite is now 28 tests.

## Low

- [x] **Drop unused Alembic dependency** — removed from `backend/pyproject.toml`; lockfile resynced.
- [x] **Guard `pywin32` imports** — already conditional: `pyproject.toml` declares it under `platform_system == 'Windows'`, and `import win32crypt` is inside the `sys.platform == "win32"` branch in `core/secret_store.py`. No further work required.
- [ ] **Rate limiting** on auth/AI/import endpoints — intentionally deferred; would require a new dependency (e.g. `slowapi`) and is low value for a local single-tenant tool. Leave open.
- [x] **`bcrypt` pin** — relaxed from `<4.1` to `>=4.0,<5`; bcrypt upgraded to 4.3.0.
- [x] **Database path** — `core/config.py` now defaults `DATABASE_URL` to an absolute `sqlite:///<cwd>/network_automation.db` path when the env var is unset.
- [x] **Replace deprecated `@app.on_event("startup")`** — `main.py` now uses an `@asynccontextmanager` lifespan handler passed to `FastAPI(lifespan=...)`.

## Outstanding / Future Enhancements

- **Rate limiting** (Low) — deferred. Tracked in `README.md` under Future Enhancements. Candidate implementation: `slowapi` middleware with per-IP limits on `/auth/login`, `/auth/register`, `/ai/generate-script`, and `/inventory/import-csv`.
