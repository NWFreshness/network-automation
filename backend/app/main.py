from fastapi import FastAPI

from app.api import ai, auth, inventory, runs, scripts, secrets
from app.core.config import get_settings
from app.core.database import create_db_and_tables
from app import models


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name)
    app.include_router(auth.router)
    app.include_router(secrets.router)
    app.include_router(inventory.router)
    app.include_router(scripts.router)
    app.include_router(ai.router)
    app.include_router(runs.router)

    @app.on_event("startup")
    def on_startup() -> None:
        create_db_and_tables()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
