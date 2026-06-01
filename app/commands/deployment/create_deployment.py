import asyncio
from dataclasses import dataclass, field

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.services.deployment_service import DeploymentService
from app.services.deployment_background import run_deployment

@dataclass
class CreateDeploymentCommand:
    tenant_id: int
    slug: str
    image: str
    env_vars: dict[str, str] = field(default_factory=dict)
    memory_limit: str | None = None
    cpu_limit: float | None = None


async def handle(cmd: CreateDeploymentCommand, uow: UnitOfWork) -> int:
    async with uow:
        service = DeploymentService(uow)
        deployment_id = await service.create(
            tenant_id=cmd.tenant_id,
            slug=cmd.slug,
            image=cmd.image,
            env_vars=cmd.env_vars,
            memory_limit=cmd.memory_limit,
            cpu_limit=cmd.cpu_limit,
        )
        await uow.commit()    

    asyncio.create_task(run_deployment(deployment_id))
    return deployment_id
