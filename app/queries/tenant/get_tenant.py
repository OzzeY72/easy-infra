from dataclasses import dataclass

from app.domain.models.tenant import Tenant
from app.infrastructure.database.unit_of_work import UnitOfWork


@dataclass
class GetTenantQuery:
    tenant_id: int


async def handle(query: GetTenantQuery, uow: UnitOfWork) -> Tenant | None:
    async with uow:
        return await uow.tenants.get_by_id(query.tenant_id)
