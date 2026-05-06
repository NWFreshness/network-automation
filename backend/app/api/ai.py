import httpx
from fastapi import APIRouter, Depends, HTTPException

from app.core.secret_store import decrypt_secret
from app.core.security import get_current_user
from app.models.user import AppUser
from app.schemas.ai import GenerateScriptRequest, GenerateScriptResponse
from app.services.ai_providers import select_provider


router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/generate-script", response_model=GenerateScriptResponse)
async def generate_script(
    payload: GenerateScriptRequest,
    current_user: AppUser = Depends(get_current_user),
) -> GenerateScriptResponse:
    provider_name = current_user.selected_ai_provider
    if provider_name == "openai":
        encrypted_key = current_user.encrypted_openai_api_key
    elif provider_name == "deepseek":
        encrypted_key = current_user.encrypted_deepseek_api_key
    else:
        raise HTTPException(status_code=400, detail="Select an AI provider in settings")
    if not encrypted_key:
        raise HTTPException(status_code=400, detail="Missing API key for selected provider")
    provider = select_provider(provider_name, decrypt_secret(encrypted_key))
    try:
        source = await provider.generate_script(payload.prompt)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"{provider.name} returned {exc.response.status_code}: {exc.response.text[:200]}",
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502, detail=f"{provider.name} request failed: {exc}"
        ) from exc
    return GenerateScriptResponse(provider=provider.name, source=source)
