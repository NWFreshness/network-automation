from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class AutomationScript(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    description: str | None = None
    filename: str
    created_by_user_id: int = Field(foreign_key="appuser.id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
