from dataclasses import dataclass

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.services.deployment_service import DeploymentService


@dataclass
class DeleteDeploymentCommand:
    deployment_id: int
    tenant_id: int


async def handle(cmd: DeleteDeploymentCommand, uow: UnitOfWork) -> None:
    async with uow:
        service = DeploymentService(uow)
        await service.delete(cmd.deployment_id, cmd.tenant_id)
        await uow.commit()
