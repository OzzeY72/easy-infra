from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.models.base import BaseModel, TimestampMixin, SoftDeleteMixin


class Site(BaseModel, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "sites"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    # DNS label that becomes <slug>.<base_domain> on publish
    slug: Mapped[str] = mapped_column(String(63), unique=True, nullable=False, index=True)

    # GrapesJS project JSON — reloaded into the editor when reopened
    grapes_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    # Rendered output, persisted so we can (re)build the Docker image on publish
    html: Mapped[str | None] = mapped_column(Text, nullable=True)
    css: Mapped[str | None] = mapped_column(Text, nullable=True)

    # FK to the last published Deployment; null until first publish
    deployment_id: Mapped[int | None] = mapped_column(
        ForeignKey("deployments.id"), nullable=True
    )

    tenant: Mapped["Tenant"] = relationship(foreign_keys=[tenant_id])
    deployment: Mapped["Deployment | None"] = relationship(foreign_keys=[deployment_id])
