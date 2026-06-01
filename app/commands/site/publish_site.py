import asyncio
from dataclasses import dataclass

from app.infrastructure.database.unit_of_work import UnitOfWork
from app.schemas.deployment import DeploymentCreateResponse
from app.services.site_service import SiteService


@dataclass
class PublishSiteCommand:
    site_id: int
    tenant_id: int


async def handle(cmd: PublishSiteCommand, uow: UnitOfWork) -> DeploymentCreateResponse:
    async with uow:
        service = SiteService(uow)
        site, deployment_id = await service.prepare_publish(cmd.site_id, cmd.tenant_id)
        is_republish = site.deployment_id == deployment_id and site.deployment_id is not None
        await uow.commit()

    from app.services.site_background import build_and_deploy_site, rebuild_and_redeploy_site

    if is_republish:
        asyncio.create_task(rebuild_and_redeploy_site(cmd.site_id, deployment_id))
    else:
        asyncio.create_task(build_and_deploy_site(cmd.site_id, deployment_id))

    return DeploymentCreateResponse(id=deployment_id, status="PENDING")
