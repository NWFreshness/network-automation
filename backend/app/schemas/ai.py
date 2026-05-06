from pydantic import BaseModel, Field


class GenerateScriptRequest(BaseModel):
    prompt: str = Field(min_length=1)


class GenerateScriptResponse(BaseModel):
    provider: str
    source: str
