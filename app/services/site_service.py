import re

from app.domain.exceptions import (
    DeploymentNotFoundError,
    SiteHasNoContentError,
    SiteNotFoundError,
    SlugAlreadyExistsError,
    TenantNotFoundError,
)
from app.domain.models.deployment import Deployment, DeploymentStatus
from app.domain.models.site import Site
from app.infrastructure.database.unit_of_work import UnitOfWork

_SLUG_RE = re.compile(r"^[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?$")


def _validate_slug(slug: str) -> None:
    if not _SLUG_RE.match(slug):
        raise ValueError(
            f"Invalid slug '{slug}': must be lowercase alphanumeric with hyphens, max 63 chars"
        )


class SiteService:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def create(self, tenant_id: int, name: str, slug: str) -> int:
        tenant = await self._uow.tenants.get_by_id(tenant_id)
        if not tenant:
            raise TenantNotFoundError(f"Tenant {tenant_id} not found")

        _validate_slug(slug)

        if await self._uow.sites.get_by_slug(slug):
            raise SlugAlreadyExistsError(f"Slug '{slug}' is already in use by another site")
        # also check the deployments table so we don't conflict at publish time
        if await self._uow.deployments.get_by_slug(slug):
            raise SlugAlreadyExistsError(f"Slug '{slug}' is already in use by a deployment")

        site = Site(tenant_id=tenant_id, name=name, slug=slug)
        await self._uow.sites.add(site)
        await self._uow._session.flush()
        return site.id

    async def save_content(
        self,
        site_id: int,
        tenant_id: int,
        grapes_data: dict,
        html: str,
        css: str,
    ) -> None:
        site = await self._uow.sites.get_by_id_and_tenant(site_id, tenant_id)
        if not site:
            raise SiteNotFoundError(f"Site {site_id} not found")
        site.grapes_data = grapes_data
        site.html = html
        site.css = css

    async def prepare_publish(self, site_id: int, tenant_id: int) -> tuple[Site, int]:
        site = await self._uow.sites.get_by_id_and_tenant(site_id, tenant_id)
        if not site:
            raise SiteNotFoundError(f"Site {site_id} not found")
        if not site.html:
            raise SiteHasNoContentError("Save the site in the editor before publishing")

        image_tag = f"site-{site.slug}:latest"

        if site.deployment_id is None:
            deployment = Deployment(
                tenant_id=tenant_id,
                slug=site.slug,
                image=image_tag,
                env_vars={},
                status=DeploymentStatus.PENDING,
            )
            await self._uow.deployments.add(deployment)
            await self._uow._session.flush()
            site.deployment_id = deployment.id
            return site, deployment.id
        else:
            deployment = await self._uow.deployments.get_by_id(site.deployment_id)
            if not deployment:
                raise DeploymentNotFoundError(
                    f"Deployment {site.deployment_id} linked to site no longer exists"
                )
            deployment.status = DeploymentStatus.RESTART_REQUESTED
            deployment.error_message = None
            deployment.image = image_tag  # image tag stays the same, but content changes
            return site, deployment.id

    async def delete(self, site_id: int, tenant_id: int) -> None:
        site = await self._uow.sites.get_by_id_and_tenant(site_id, tenant_id)
        if not site:
            raise SiteNotFoundError(f"Site {site_id} not found")
        await self._uow.sites.delete(site)
