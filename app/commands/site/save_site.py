from dataclasses import dataclass, field

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.services.site_service import SiteService


@dataclass
class SaveSiteCommand:
    site_id: int
    tenant_id: int
    grapes_data: dict = field(default_factory=dict)
    html: str = ""
    css: str = ""


async def handle(cmd: SaveSiteCommand, uow: UnitOfWork) -> None:
    async with uow:
        service = SiteService(uow)
        await service.save_content(
            site_id=cmd.site_id,
            tenant_id=cmd.tenant_id,
            grapes_data=cmd.grapes_data,
            html=cmd.html,
            css=cmd.css,
        )
        await uow.commit()
