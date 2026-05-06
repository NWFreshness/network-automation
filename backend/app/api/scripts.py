from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.script import AutomationScript
from app.models.user import AppUser
from app.schemas.script import ScriptCreate, ScriptRead
from app.services.script_storage import save_script_source
from app.services.script_validator import ScriptValidationError, validate_script_source


router = APIRouter(prefix="/scripts", tags=["scripts"])


@router.post("", response_model=ScriptRead)
def create_script(
    payload: ScriptCreate,
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> ScriptRead:
    try:
        validate_script_source(payload.source)
    except ScriptValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    filename = save_script_source(payload.source)
    script = AutomationScript(
        name=payload.name,
        description=payload.description,
        filename=filename,
        created_by_user_id=current_user.id or 0,
    )
    session.add(script)
    session.commit()
    session.refresh(script)
    return ScriptRead.model_validate(script, from_attributes=True)


@router.get("", response_model=list[ScriptRead])
def list_scripts(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[ScriptRead]:
    scripts = session.exec(select(AutomationScript)).all()
    return [ScriptRead.model_validate(script, from_attributes=True) for script in scripts]
