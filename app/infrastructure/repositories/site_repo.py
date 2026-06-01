from sqlalchemy import select

from app.domain.models.site import Site
from app.infrastructure.repositories.base import BaseRepository


class SiteRepository(BaseRepository[Site]):
    model = Site

    async def get_by_slug(self, slug: str) -> Site | None:
        result = await self._session.execute(
            select(Site).where(Site.slug == slug, Site.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def get_by_id_and_tenant(self, site_id: int, tenant_id: int) -> Site | None:
        result = await self._session.execute(
            select(Site).where(
                Site.id == site_id,
                Site.tenant_id == tenant_id,
                Site.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def list_by_tenant(self, tenant_id: int) -> list[Site]:
        result = await self._session.execute(
            select(Site).where(
                Site.tenant_id == tenant_id,
                Site.deleted_at.is_(None),
            ).order_by(Site.created_at.desc())
        )
        return list(result.scalars().all())
