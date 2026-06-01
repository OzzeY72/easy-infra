from dataclasses import dataclass

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.services.site_service import SiteService


@dataclass
class CreateSiteCommand:
    tenant_id: int
    name: str
    slug: str


async def handle(cmd: CreateSiteCommand, uow: UnitOfWork) -> int:
    async with uow:
        service = SiteService(uow)
        site_id = await service.create(
            tenant_id=cmd.tenant_id,
            name=cmd.name,
            slug=cmd.slug,
        )
        await uow.commit()
    return site_id
