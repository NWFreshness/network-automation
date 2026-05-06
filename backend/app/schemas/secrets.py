from pydantic import BaseModel


class UserSettingsRequest(BaseModel):
    tacacs_username: str | None = None
    tacacs_password: str | None = None
    selected_ai_provider: str | None = None
    openai_api_key: str | None = None
    deepseek_api_key: str | None = None


class UserSettingsResponse(BaseModel):
    tacacs_username: str | None
    has_tacacs_password: bool
    selected_ai_provider: str | None
    has_openai_api_key: bool
    has_deepseek_api_key: bool
