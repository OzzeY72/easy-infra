import re
from datetime import datetime

from pydantic import BaseModel, computed_field, field_validator

_SLUG_RE = re.compile(r"^[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?$")


class SiteCreate(BaseModel):
    name: str
    slug: str

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        if not _SLUG_RE.match(v):
            raise ValueError("slug must be lowercase alphanumeric with hyphens, max 63 chars")
        return v


class SiteSave(BaseModel):
    grapes_data: dict
    html: str
    css: str


class SiteResponse(BaseModel):
    id: int
    tenant_id: int
    name: str
    slug: str
    grapes_data: dict | None = None
    html: str | None = None
    css: str | None = None
    deployment_id: int | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @computed_field
    @property
    def is_published(self) -> bool:
        return self.deployment_id is not None


class SiteListResponse(BaseModel):
    id: int
    tenant_id: int
    name: str
    slug: str
    deployment_id: int | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @computed_field
    @property
    def is_published(self) -> bool:
        return self.deployment_id is not None
