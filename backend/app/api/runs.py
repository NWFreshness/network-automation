import asyncio

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.inventory import Switch
from app.models.run import DeviceRunResult, ScriptRun
from app.models.script import AutomationScript
from app.models.user import AppUser
from app.schemas.run import DeviceRunResultRead, RunCreate, RunRead
from app.services.run_events import run_event_bus
from app.services.run_orchestrator import execute_run


router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("", response_model=RunRead)
async def create_run(
    payload: RunCreate,
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> RunRead:
    script = session.get(AutomationScript, payload.script_id)
    if script is None:
        raise HTTPException(status_code=404, detail="Script not found")
    if not current_user.tacacs_username or not current_user.encrypted_tacacs_password:
        raise HTTPException(status_code=400, detail="TACACS credentials are required")
    run = ScriptRun(
        user_id=current_user.id or 0,
        script_id=script.id or 0,
        concurrency=payload.concurrency,
        status="queued",
    )
    session.add(run)
    session.commit()
    session.refresh(run)

    query = select(Switch)
    if payload.all_enabled:
        query = query.where(Switch.enabled == True)  # noqa: E712
    elif payload.site_ids:
        query = query.where(Switch.site_id.in_(payload.site_ids))
    elif payload.switch_ids:
        query = query.where(Switch.id.in_(payload.switch_ids))
    else:
        raise HTTPException(status_code=400, detail="Select at least one target")

    targets = session.exec(query).all()
    for switch in targets:
        session.add(DeviceRunResult(run_id=run.id or 0, switch_id=switch.id or 0, status="pending"))
    session.commit()

    await run_event_bus.publish(run.id or 0, "Run queued")
    asyncio.create_task(execute_run(run.id or 0, payload.variables))
    return RunRead.model_validate(run, from_attributes=True)


@router.get("", response_model=list[RunRead])
def list_runs(
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> list[RunRead]:
    runs = session.exec(
        select(ScriptRun).where(ScriptRun.user_id == current_user.id)
    ).all()
    return [RunRead.model_validate(run, from_attributes=True) for run in runs]


def _load_owned_run(session: Session, run_id: int, current_user: AppUser) -> ScriptRun:
    run = session.get(ScriptRun, run_id)
    if run is None or run.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.get("/{run_id}/events")
async def run_events(
    run_id: int,
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> StreamingResponse:
    _load_owned_run(session, run_id, current_user)

    async def stream():
        async for message in run_event_bus.subscribe(run_id):
            yield f"data: {message}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")


@router.get("/{run_id}/results", response_model=list[DeviceRunResultRead])
def run_results(
    run_id: int,
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> list[DeviceRunResultRead]:
    _load_owned_run(session, run_id, current_user)
    results = session.exec(select(DeviceRunResult).where(DeviceRunResult.run_id == run_id)).all()
    return [DeviceRunResultRead.model_validate(result, from_attributes=True) for result in results]
