from pydantic import BaseModel, field_validator


class GenerateRequest(BaseModel):
    prompt: str

    @field_validator("prompt")
    @classmethod
    def not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Prompt must not be empty")
        if len(v) > 2000:
            raise ValueError("Prompt must be 2000 characters or fewer")
        return v


class GenerateResponse(BaseModel):
    html: str
    css: str
