import os
import secrets
import sys
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


class Settings(BaseModel):
    app_name: str = "Network Automation"
    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 480
    script_storage_dir: Path
    cors_origins: list[str]


def _resolve_jwt_secret() -> str:
    secret = os.getenv("JWT_SECRET")
    if secret:
        return secret
    print(
        "WARNING: JWT_SECRET is not set; generating an ephemeral per-process secret. "
        "Tokens will not survive a restart. Set JWT_SECRET in production.",
        file=sys.stderr,
    )
    return secrets.token_urlsafe(48)


def _resolve_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    return f"sqlite:///{(Path.cwd() / 'network_automation.db').as_posix()}"


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=_resolve_database_url(),
        jwt_secret=_resolve_jwt_secret(),
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
        access_token_minutes=int(os.getenv("ACCESS_TOKEN_MINUTES", "480")),
        script_storage_dir=Path(os.getenv("SCRIPT_STORAGE_DIR", "data/scripts")),
        cors_origins=[
            origin.strip()
            for origin in os.getenv(
                "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
            ).split(",")
            if origin.strip()
        ],
    )
