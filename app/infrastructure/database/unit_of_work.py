from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.infrastructure.repositories.deployment_repo import DeploymentRepository
from app.infrastructure.repositories.site_repo import SiteRepository
from app.infrastructure.repositories.tenant_repo import TenantRepository


class UnitOfWork:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def __aenter__(self) -> "UnitOfWork":
        self._session: AsyncSession = self._session_factory()
        self.deployments = DeploymentRepository(self._session)
        self.tenants = TenantRepository(self._session)
        self.sites = SiteRepository(self._session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type:
            await self._session.rollback()
        await self._session.close()

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()
