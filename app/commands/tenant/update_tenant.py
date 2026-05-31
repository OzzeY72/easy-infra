from dataclasses import dataclass

from app.domain.exceptions import TenantNotFoundError
from app.infrastructure.database.unit_of_work import UnitOfWork


@dataclass
class UpdateTenantCommand:
    tenant_id: int
    name: str | None = None
    is_active: bool | None = None


async def handle(cmd: UpdateTenantCommand, uow: UnitOfWork) -> None:
    async with uow:
        tenant = await uow.tenants.get_by_id(cmd.tenant_id)
        if not tenant:
            raise TenantNotFoundError(f"Tenant {cmd.tenant_id} not found")
        if cmd.name is not None:
            tenant.name = cmd.name
        if cmd.is_active is not None:
            tenant.is_active = cmd.is_active
        await uow.commit()
