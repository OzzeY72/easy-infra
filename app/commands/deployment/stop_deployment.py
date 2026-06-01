import asyncio
from dataclasses import dataclass

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.infrastructure.docker.client import DockerClient
from app.infrastructure.database.session import session_factory
from app.infrastructure.websocket.manager import ws_manager
from app.domain.models.deployment import DeploymentStatus
from app.services.deployment_service import DeploymentService


@dataclass
class StopDeploymentCommand:
    deployment_id: int
    tenant_id: int


async def handle(cmd: StopDeploymentCommand, uow: UnitOfWork) -> None:
    async with uow:
        service = DeploymentService(uow)
        await service.stop(cmd.deployment_id, cmd.tenant_id)
        # grab container_id while session is open
        dep = await uow.deployments.get_by_id_and_tenant(cmd.deployment_id, cmd.tenant_id)
        container_id = dep.container_id if dep else None
        await uow.commit()

    await ws_manager.broadcast(
        cmd.deployment_id,
        {"deploymentId": cmd.deployment_id, "status": DeploymentStatus.STOP_REQUESTED},
    )

    asyncio.create_task(_do_stop(cmd.deployment_id, container_id))


async def _do_stop(deployment_id: int, container_id: str | None) -> None:
    if container_id:
        docker = DockerClient()
        await docker.stop_container(container_id)

    from app.infrastructure.database.unit_of_work import UnitOfWork as _UoW

    async with _UoW(session_factory) as uow:
        dep = await uow.deployments.get_by_id(deployment_id)
        if dep:
            dep.status = DeploymentStatus.STOPPED
        await uow.commit()

    await ws_manager.broadcast(
        deployment_id,
        {"deploymentId": deployment_id, "status": DeploymentStatus.STOPPED},
    )
