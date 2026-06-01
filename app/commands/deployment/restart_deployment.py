import asyncio
from dataclasses import dataclass

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.infrastructure.websocket.manager import ws_manager
from app.domain.models.deployment import DeploymentStatus
from app.services.deployment_service import DeploymentService


@dataclass
class RestartDeploymentCommand:
    deployment_id: int
    tenant_id: int


async def handle(cmd: RestartDeploymentCommand, uow: UnitOfWork) -> None:
    async with uow:
        service = DeploymentService(uow)
        await service.request_restart(cmd.deployment_id, cmd.tenant_id)
        await uow.commit()

    # notify subscribers that restart was accepted
    await ws_manager.broadcast(
        cmd.deployment_id,
        {"deploymentId": cmd.deployment_id, "status": DeploymentStatus.RESTART_REQUESTED},
    )

    from app.services.deployment_background import restart_deployment

    asyncio.create_task(restart_deployment(cmd.deployment_id))
