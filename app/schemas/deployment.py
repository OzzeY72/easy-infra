from datetime import datetime

from pydantic import BaseModel


class DeploymentCreate(BaseModel):
    image: str
    env_vars: dict[str, str] = {}
    memory_limit: str | None = None
    cpu_limit: float | None = None


class DeploymentResponse(BaseModel):
    id: int
    tenant_id: int
    image: str
    container_id: str | None
    subdomain: str
    status: str
    memory_limit: str | None
    cpu_limit: float | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
