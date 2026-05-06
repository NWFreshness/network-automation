from sqlmodel import Field, SQLModel


class AppUser(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password_hash: str
    tacacs_username: str | None = None
    encrypted_tacacs_password: str | None = None
    selected_ai_provider: str | None = None
    encrypted_openai_api_key: str | None = None
    encrypted_deepseek_api_key: str | None = None
