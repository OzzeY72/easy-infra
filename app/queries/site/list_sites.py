from dataclasses import dataclass

from app.domain.models.site import Site
from app.infrastructure.database.unit_of_work import UnitOfWork


@dataclass
class ListSitesQuery:
    tenant_id: int


async def handle(query: ListSitesQuery, uow: UnitOfWork) -> list[Site]:
    async with uow:
        return await uow.sites.list_by_tenant(query.tenant_id)
