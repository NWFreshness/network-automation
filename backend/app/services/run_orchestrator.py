"""Background orchestrator that executes a queued ScriptRun against its targets."""

import asyncio
from datetime import datetime, timezone

from sqlmodel import Session, select

from app.core import database
from app.core.secret_store import decrypt_secret
from app.models.inventory import Switch
from app.models.run import DeviceRunResult, ScriptRun
from app.models.script import AutomationScript
from app.models.user import AppUser
from app.services.run_events import run_event_bus
from app.services.runner import DeviceRunTarget, execute_script_in_subprocess
from app.services.script_storage import read_script_source


def _set_run_status(run_id: int, status: str, ended: bool = False) -> None:
    with Session(database.engine) as session:
        run = session.get(ScriptRun, run_id)
        if run is None:
            return
        run.status = status
        if ended:
            run.ended_at = datetime.now(timezone.utc)
        session.add(run)
        session.commit()


def _save_result(result_id: int, status: str, logs: str, output: str, error: str | None) -> None:
    with Session(database.engine) as session:
        result = session.get(DeviceRunResult, result_id)
        if result is None:
            return
        result.status = status
        result.logs = logs
        result.output = output
        result.error = error
        session.add(result)
        session.commit()


async def execute_run(run_id: int, variables: dict[str, str]) -> None:
    with Session(database.engine) as session:
        run = session.get(ScriptRun, run_id)
        if run is None:
            return
        script = session.get(AutomationScript, run.script_id)
        user = session.get(AppUser, run.user_id)
        results = session.exec(
            select(DeviceRunResult).where(DeviceRunResult.run_id == run_id)
        ).all()
        switch_ids = [result.switch_id for result in results]
        switches = session.exec(select(Switch).where(Switch.id.in_(switch_ids))).all()
        switches_by_id = {switch.id: switch for switch in switches}
        concurrency = run.concurrency

    if script is None or user is None or not user.encrypted_tacacs_password:
        _set_run_status(run_id, "failed", ended=True)
        await run_event_bus.publish(run_id, "Run failed: missing script or credentials")
        return

    source = read_script_source(script.filename)
    username = user.tacacs_username or ""
    password = decrypt_secret(user.encrypted_tacacs_password)

    _set_run_status(run_id, "running")
    await run_event_bus.publish(run_id, "Run started")

    semaphore = asyncio.Semaphore(concurrency)

    async def run_one(result: DeviceRunResult) -> None:
        switch = switches_by_id.get(result.switch_id)
        if switch is None:
            _save_result(result.id or 0, "failed", "", "", "Switch not found")
            return
        target = DeviceRunTarget(
            id=switch.id or 0,
            name=switch.name,
            host=switch.host,
            device_type=switch.device_type,
        )
        async with semaphore:
            await run_event_bus.publish(run_id, f"{switch.name}: starting")
            outcome = await execute_script_in_subprocess(
                source, target, variables, username, password
            )
            _save_result(
                result.id or 0,
                outcome.status,
                outcome.logs,
                outcome.output,
                outcome.error,
            )
            await run_event_bus.publish(run_id, f"{switch.name}: {outcome.status}")

    await asyncio.gather(*(run_one(result) for result in results))

    _set_run_status(run_id, "completed", ended=True)
    await run_event_bus.publish(run_id, "Run completed")
