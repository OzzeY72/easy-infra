from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.models.base import BaseModel, TimestampMixin, SoftDeleteMixin


class DeploymentStatus:
    PENDING = "PENDING"
    QUEUED = "QUEUED"
    PULLING = "PULLING"
    DEPLOYING = "DEPLOYING"
    RUNNING = "RUNNING"
    FAILED = "FAILED"
    STOP_REQUESTED = "STOP_REQUESTED"
    STOPPED = "STOPPED"
    RESTART_REQUESTED = "RESTART_REQUESTED"

    # statuses that mean the deployment is still in motion
    IN_PROGRESS = {PENDING, QUEUED, PULLING, DEPLOYING, RESTART_REQUESTED, STOP_REQUESTED}
    TERMINAL = {RUNNING, FAILED, STOPPED}


class Deployment(BaseModel, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "deployments"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(63), unique=True, nullable=False)
    image: Mapped[str] = mapped_column(String(255), nullable=False)
    container_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default=DeploymentStatus.PENDING)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    env_vars: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    memory_limit: Mapped[str | None] = mapped_column(String(16), nullable=True)
    cpu_limit: Mapped[float | None] = mapped_column(nullable=True)

    tenant: Mapped["Tenant"] = relationship(back_populates="deployments")
