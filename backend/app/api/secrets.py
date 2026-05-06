from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.core.database import get_session
from app.core.secret_store import encrypt_secret
from app.core.security import get_current_user
from app.models.user import AppUser
from app.schemas.secrets import UserSettingsRequest, UserSettingsResponse


router = APIRouter(prefix="/settings", tags=["settings"])


def _settings_response(user: AppUser) -> UserSettingsResponse:
    return UserSettingsResponse(
        tacacs_username=user.tacacs_username,
        has_tacacs_password=bool(user.encrypted_tacacs_password),
        selected_ai_provider=user.selected_ai_provider,
        has_openai_api_key=bool(user.encrypted_openai_api_key),
        has_deepseek_api_key=bool(user.encrypted_deepseek_api_key),
    )


@router.get("", response_model=UserSettingsResponse)
def get_settings(current_user: AppUser = Depends(get_current_user)) -> UserSettingsResponse:
    return _settings_response(current_user)


@router.put("", response_model=UserSettingsResponse)
def update_settings(
    payload: UserSettingsRequest,
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> UserSettingsResponse:
    current_user.tacacs_username = payload.tacacs_username
    current_user.selected_ai_provider = payload.selected_ai_provider
    if payload.tacacs_password:
        current_user.encrypted_tacacs_password = encrypt_secret(payload.tacacs_password)
    if payload.openai_api_key:
        current_user.encrypted_openai_api_key = encrypt_secret(payload.openai_api_key)
    if payload.deepseek_api_key:
        current_user.encrypted_deepseek_api_key = encrypt_secret(payload.deepseek_api_key)
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return _settings_response(current_user)
