from functools import lru_cache
from pathlib import Path
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Network Automation"
    database_url: str = "sqlite:///./network_automation.db"
    jwt_secret: str = "change-this-local-development-secret"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 480
    script_storage_dir: Path = Path("data/scripts")


@lru_cache
def get_settings() -> Settings:
    return Settings()
