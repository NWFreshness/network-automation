# Network Automation App Design

Date: 2026-05-06

## Summary

Build a single-machine, Windows-installable local web app for running Netmiko-based automation against Cisco Catalyst 3850 and 9300 switches. The app will support multiple local app login accounts. Each app user stores their own TACACS credentials and AI provider keys, while switch inventory, uploaded scripts, and run history are shared across the application.

The v1 app will use a FastAPI backend, SQLite database, React frontend, and a local browser UI launched from Windows.

## Goals

- Install and run on a Windows computer.
- Provide a local browser UI for inventory, scripts, AI generation, execution, and logs.
- Allow multiple app login accounts on the same local installation.
- Persist each user's TACACS credentials securely.
- Persist each user's OpenAI and DeepSeek API keys securely.
- Manage Cisco IOS/IOS-XE switch inventory by site.
- Support manual inventory management plus CSV import/export.
- Store uploaded scripts globally so all app users can see and run them.
- Generate draft scripts through OpenAI or DeepSeek.
- Run scripts against selected switches, selected sites, or all enabled switches.
- Allow each run to use a user-selected concurrency limit.
- Show live run output and save run logs/results for later review and export.

## Non-Goals For V1

- Role-based permissions.
- Central server deployment for multiple PCs.
- Non-Cisco device support.
- Full Python sandboxing.
- Scheduled recurring runs.
- Git integration for script version control.
- External secrets manager integration.
- Email, chat, or push notifications.

## Architecture

The application will be split into four main parts:

1. **FastAPI backend**
   Handles app authentication, inventory APIs, script storage, AI provider calls, script validation, run orchestration, live log streaming, run history, and export endpoints.

2. **SQLite database**
   Stores local users, sites, switches, scripts, run records, per-device run results, and non-secret settings.

3. **Encrypted secret storage**
   Stores per-user TACACS passwords and per-user AI provider API keys encrypted with Windows user-level protection. The database persists encrypted values only. Windows encryption protects secrets from other Windows profiles and offline database inspection; app-login account separation is enforced by backend authorization.

4. **React frontend**
   Provides the local web interface: login, user settings, inventory manager, script library, AI script creator, run launcher, live output, and run history.

The app will run locally on the Windows machine. A launcher or install script will start the backend and open the browser UI.

## Users And Secrets

The app will support multiple local app login accounts. Each user will have:

- username
- password hash
- TACACS username
- encrypted TACACS password
- selected AI provider
- encrypted OpenAI API key
- encrypted DeepSeek API key

TACACS credentials and AI keys are private to the app user that entered them through backend authorization checks. Uploaded scripts and inventory are shared app-wide.

## Inventory

Inventory is organized as sites containing switches.

Each site stores:

- name
- optional description

Each switch stores:

- site
- display name
- hostname or IP address
- device type fixed to Cisco IOS/IOS-XE
- optional description
- enabled or disabled status

Users can add and edit sites and switches manually. Users can also import and export inventory with CSV. CSV import will validate required fields, report row-level errors, and avoid silently overwriting existing devices unless the user explicitly chooses an update behavior.

## Script Library

Uploaded scripts are shared globally across all app users. A script must be a Python file that defines:

```python
def run(connection, device, variables, logger):
    ...
```

The backend owns Netmiko connection setup and passes an authenticated connection into the script. This keeps credential handling, logging, timeouts, and connection lifecycle consistent.

Before saving or running a script, the app will validate that the required `run` function exists. V1 treats uploaded scripts as trusted local admin content. It will not attempt to provide a hardened Python sandbox.

## AI Script Creation

Each app user can configure OpenAI and/or DeepSeek API keys and choose the active provider. The AI script creator will:

- accept a natural-language prompt
- include the required script interface in the provider prompt
- generate a draft Python script
- let the user review and edit the draft
- validate the script interface before saving
- save approved scripts into the shared script library

The AI feature creates drafts only. Users are expected to review generated scripts before running them against switches.

## Script Execution

To start a run, a user chooses:

- one script
- target switches, target sites, or all enabled switches
- runtime variables, if the script needs them
- concurrency limit

For each target switch, the backend will:

- load the current user's TACACS credentials
- create a Netmiko SSH connection to the Cisco IOS/IOS-XE device
- call the script's `run(connection, device, variables, logger)` function
- stream live logs to the UI
- save final logs and status
- close the connection cleanly

The concurrency limit controls how many devices can run at the same time. This lets users balance speed with caution on production networks.

## Run History And Logging

Each run records:

- user who started it
- script name and script version metadata
- selected targets
- concurrency setting
- start and end time
- overall status
- per-device status
- live log stream
- saved final logs and output
- errors and tracebacks when failures occur

Per-device statuses include pending, running, success, failed, and skipped. Users can review previous runs and export logs/results.

## Error Handling

The backend will distinguish between:

- authentication failures
- SSH connection failures
- Netmiko timeout failures
- script validation failures
- script runtime exceptions
- AI provider failures
- CSV validation failures

Errors should be visible in the UI and saved in run history when they occur during execution.

## Testing Strategy

V1 should include focused automated tests for:

- user authentication and password hashing
- per-user secret encryption/decryption boundaries
- site and switch CRUD behavior
- CSV import validation
- script interface validation
- run orchestration behavior with mocked Netmiko connections
- AI provider adapter behavior with mocked provider responses

Manual verification should include:

- Windows local launch flow
- browser login and settings flow
- inventory CSV import/export
- live log streaming
- running a safe test script against a mock or lab device

## Implementation Notes

Use Python for the backend because Netmiko is Python-native. Keep the script execution path isolated behind a service boundary so future work can add stronger sandboxing, scheduling, or additional device platforms without rewriting the UI.

Use SQLite for v1 to avoid requiring a separate database server on Windows. Keep schema migrations explicit so the app can upgrade local installations over time.

The frontend should be a practical operations dashboard, not a marketing page. Prioritize dense, scannable inventory and run status views, clear execution controls, and fast access to logs.
