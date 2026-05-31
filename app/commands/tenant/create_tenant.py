from dataclasses import dataclass

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.services.tenant_service import TenantService


@dataclass
class CreateTenantCommand:
    slug: str
    name: str
    email: str
    password: str


async def handle(cmd: CreateTenantCommand, uow: UnitOfWork) -> int:
    async with uow:
        service = TenantService(uow)
        tenant_id = await service.register(
            slug=cmd.slug,
            name=cmd.name,
            email=cmd.email,
            password=cmd.password,
        )
        await uow.commit()
    return tenant_id
