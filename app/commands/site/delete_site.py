from dataclasses import dataclass

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.services.site_service import SiteService


@dataclass
class DeleteSiteCommand:
    site_id: int
    tenant_id: int


async def handle(cmd: DeleteSiteCommand, uow: UnitOfWork) -> None:
    async with uow:
        service = SiteService(uow)
        await service.delete(cmd.site_id, cmd.tenant_id)
        await uow.commit()
