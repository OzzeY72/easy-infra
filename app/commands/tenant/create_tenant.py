from dataclasses import dataclass

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.services.tenant_service import TenantService


@dataclass
class CreateTenantCommand:
    name: str
    email: str
    password: str


async def handle(cmd: CreateTenantCommand, uow: UnitOfWork) -> int:
    async with uow:
        service = TenantService(uow)
        tenant_id = await service.register(
            name=cmd.name,
            email=cmd.email,
            password=cmd.password,
        )
        await uow.commit()
    return tenant_id
