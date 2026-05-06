import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


class Settings(BaseModel):
    app_name: str = "Network Automation"
    database_url: str = "sqlite:///./network_automation.db"
    jwt_secret: str = "change-this-local-development-secret"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 480
    script_storage_dir: Path = Path("data/scripts")


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./network_automation.db"),
        jwt_secret=os.getenv("JWT_SECRET", "change-this-local-development-secret"),
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
        access_token_minutes=int(os.getenv("ACCESS_TOKEN_MINUTES", "480")),
        script_storage_dir=Path(os.getenv("SCRIPT_STORAGE_DIR", "data/scripts")),
    )
