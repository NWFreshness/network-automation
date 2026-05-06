from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class ScriptRun(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="appuser.id")
    script_id: int = Field(foreign_key="automationscript.id")
    concurrency: int
    status: str = "pending"
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    ended_at: datetime | None = None


class DeviceRunResult(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    run_id: int = Field(foreign_key="scriptrun.id", index=True)
    switch_id: int = Field(foreign_key="switch.id")
    status: str = "pending"
    logs: str = ""
    output: str = ""
    error: str | None = None
