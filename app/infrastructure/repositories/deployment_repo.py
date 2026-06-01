from sqlalchemy import select

from app.domain.models.deployment import Deployment
from app.infrastructure.repositories.base import BaseRepository


class DeploymentRepository(BaseRepository[Deployment]):
    model = Deployment

    async def get_by_slug(self, slug: str) -> Deployment | None:
        result = await self._session.execute(
            select(Deployment).where(
                Deployment.slug == slug,
                Deployment.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_by_id_and_tenant(
        self, deployment_id: int, tenant_id: int
    ) -> Deployment | None:
        result = await self._session.execute(
            select(Deployment).where(
                Deployment.id == deployment_id,
                Deployment.tenant_id == tenant_id,
                Deployment.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def list_by_tenant(self, tenant_id: int) -> list[Deployment]:
        result = await self._session.execute(
            select(Deployment).where(
                Deployment.tenant_id == tenant_id,
                Deployment.deleted_at.is_(None),
            )
        )
        return list(result.scalars().all())
