from datetime import datetime

from pydantic import BaseModel, Field


class ScriptCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    source: str = Field(min_length=1)


class ScriptRead(BaseModel):
    id: int
    name: str
    description: str | None
    filename: str
    created_by_user_id: int
    created_at: datetime
