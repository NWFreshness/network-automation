from pydantic import BaseModel, Field


class SiteCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None


class SiteRead(BaseModel):
    id: int
    name: str
    description: str | None
    switch_count: int = 0


class SwitchCreate(BaseModel):
    site_id: int
    name: str = Field(min_length=1, max_length=120)
    host: str = Field(min_length=1, max_length=255)
    description: str | None = None
    enabled: bool = True


class SwitchRead(BaseModel):
    id: int
    site_id: int
    name: str
    host: str
    device_type: str
    description: str | None
    enabled: bool


class InventoryImportResponse(BaseModel):
    created_sites: int
    created_switches: int
    errors: list[str]
