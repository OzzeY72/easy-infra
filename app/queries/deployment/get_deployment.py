from dataclasses import dataclass

from app.domain.models.deployment import Deployment
from app.infrastructure.database.unit_of_work import UnitOfWork


@dataclass
class GetDeploymentQuery:
    deployment_id: int
    tenant_id: int


async def handle(query: GetDeploymentQuery, uow: UnitOfWork) -> Deployment | None:
    async with uow:
        return await uow.deployments.get_by_id_and_tenant(query.deployment_id, query.tenant_id)
