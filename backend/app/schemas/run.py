from datetime import datetime

from pydantic import BaseModel, Field


class RunCreate(BaseModel):
    script_id: int
    switch_ids: list[int] = Field(default_factory=list)
    site_ids: list[int] = Field(default_factory=list)
    all_enabled: bool = False
    variables: dict[str, str] = Field(default_factory=dict)
    concurrency: int = Field(default=3, ge=1, le=25)


class RunRead(BaseModel):
    id: int
    user_id: int
    script_id: int
    concurrency: int
    status: str
    started_at: datetime
    ended_at: datetime | None


class DeviceRunResultRead(BaseModel):
    id: int
    run_id: int
    switch_id: int
    status: str
    logs: str
    output: str
    error: str | None
