from sqlalchemy import select

from app.domain.models.tenant import Tenant
from app.infrastructure.repositories.base import BaseRepository


class TenantRepository(BaseRepository[Tenant]):
    model = Tenant

    async def get_by_slug(self, slug: str) -> Tenant | None:
        result = await self._session.execute(
            select(Tenant).where(Tenant.slug == slug, Tenant.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Tenant | None:
        result = await self._session.execute(
            select(Tenant).where(Tenant.email == email, Tenant.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def list_active(self) -> list[Tenant]:
        result = await self._session.execute(
            select(Tenant).where(Tenant.deleted_at.is_(None), Tenant.is_active.is_(True))
        )
        return list(result.scalars().all())
