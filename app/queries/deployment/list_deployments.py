from dataclasses import dataclass

from app.domain.models.deployment import Deployment
from app.infrastructure.database.unit_of_work import UnitOfWork


@dataclass
class ListDeploymentsQuery:
    tenant_id: int


async def handle(query: ListDeploymentsQuery, uow: UnitOfWork) -> list[Deployment]:
    async with uow:
        return await uow.deployments.list_by_tenant(query.tenant_id)
