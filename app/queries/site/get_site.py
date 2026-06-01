from dataclasses import dataclass

from app.domain.models.site import Site
from app.infrastructure.database.unit_of_work import UnitOfWork


@dataclass
class GetSiteQuery:
    site_id: int
    tenant_id: int


async def handle(query: GetSiteQuery, uow: UnitOfWork) -> Site | None:
    async with uow:
        return await uow.sites.get_by_id_and_tenant(query.site_id, query.tenant_id)
