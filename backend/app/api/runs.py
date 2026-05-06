from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.secret_store import decrypt_secret
from app.core.security import get_current_user
from app.models.inventory import Switch
from app.models.run import ScriptRun
from app.models.script import AutomationScript
from app.models.user import AppUser
from app.schemas.run import RunCreate, RunRead
from app.services.run_events import run_event_bus
from app.services.script_storage import read_script_source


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
    await run_event_bus.publish(run.id or 0, "Run queued")
    return RunRead.model_validate(run, from_attributes=True)


@router.get("", response_model=list[RunRead])
def list_runs(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[RunRead]:
    runs = session.exec(select(ScriptRun)).all()
    return [RunRead.model_validate(run, from_attributes=True) for run in runs]


@router.get("/{run_id}/events")
async def run_events(
    run_id: int,
    _: AppUser = Depends(get_current_user),
) -> StreamingResponse:
    async def stream():
        async for message in run_event_bus.subscribe(run_id):
            yield f"data: {message}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")
