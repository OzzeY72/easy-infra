import re
from datetime import datetime

from pydantic import BaseModel, field_validator

_SLUG_RE = re.compile(r"^[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?$")


class DeploymentCreate(BaseModel):
    slug: str
    image: str
    env_vars: dict[str, str] = {}
    memory_limit: str | None = None
    cpu_limit: float | None = None

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        if not _SLUG_RE.match(v):
            raise ValueError("slug must be lowercase alphanumeric with hyphens, max 63 chars")
        return v


class DeploymentCreateResponse(BaseModel):
    id: int
    status: str

    model_config = {"from_attributes": True}


class DeploymentResponse(BaseModel):
    id: int
    tenant_id: int
    slug: str
    image: str
    container_id: str | None
    status: str
    error_message: str | None
    env_vars: dict[str, str]
    memory_limit: str | None
    cpu_limit: float | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
