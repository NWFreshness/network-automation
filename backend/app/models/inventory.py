from sqlmodel import Field, Relationship, SQLModel


class Site(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    description: str | None = None
    switches: list["Switch"] = Relationship(back_populates="site")


class Switch(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    site_id: int = Field(foreign_key="site.id", index=True)
    name: str = Field(index=True)
    host: str = Field(index=True)
    device_type: str = "cisco_ios"
    description: str | None = None
    enabled: bool = True
    site: Site | None = Relationship(back_populates="switches")
