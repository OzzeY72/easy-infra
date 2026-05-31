import re

from app.core.config import settings
from app.domain.exceptions import (
    DeploymentNotFoundError,
    DockerOperationError,
    TenantNotFoundError,
)
from app.domain.models.deployment import Deployment
from app.infrastructure.database.unit_of_work import UnitOfWork
from app.infrastructure.docker.client import DockerClient
from app.infrastructure.docker.traefik import build_traefik_labels

_SLUG_RE = re.compile(r"^[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?$")


def _validate_slug(slug: str) -> None:
    if not _SLUG_RE.match(slug):
        raise ValueError(f"Invalid slug '{slug}': must be lowercase alphanumeric with hyphens, max 63 chars")


class DeploymentService:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow
        self._docker = DockerClient()

    async def create(
        self,
        tenant_id: int,
        image: str,
        env_vars: dict[str, str],
        memory_limit: str | None = None,
        cpu_limit: float | None = None,
    ) -> int:
        tenant = await self._uow.tenants.get_by_id(tenant_id)
        if not tenant:
            raise TenantNotFoundError(f"Tenant {tenant_id} not found")

        _validate_slug(tenant.slug)
        subdomain = f"{tenant.slug}.{settings.base_domain}"
        container_name = f"tenant-{tenant.slug}"

        deployment = Deployment(
            tenant_id=tenant_id,
            image=image,
            subdomain=tenant.slug,
            status="starting",
            memory_limit=memory_limit,
            cpu_limit=cpu_limit,
        )
        await self._uow.deployments.add(deployment)
        # flush to get deployment.id before interacting with Docker
        await self._uow._session.flush()

        labels = build_traefik_labels(subdomain=subdomain, container_name=container_name)
        try:
            container_id = await self._docker.run_container(
                image=image,
                name=container_name,
                env=env_vars,
                labels=labels,
                network=settings.docker_network,
                memory_limit=memory_limit,
                cpu_limit=cpu_limit,
            )
        except DockerOperationError:
            deployment.status = "failed"
            raise

        deployment.container_id = container_id
        deployment.status = "running"
        return deployment.id

    async def stop(self, deployment_id: int, tenant_id: int) -> None:
        deployment = await self._uow.deployments.get_by_id_and_tenant(deployment_id, tenant_id)
        if not deployment:
            raise DeploymentNotFoundError(f"Deployment {deployment_id} not found")
        if deployment.container_id:
            await self._docker.stop_container(deployment.container_id)
        deployment.status = "stopped"

    async def delete(self, deployment_id: int, tenant_id: int) -> None:
        deployment = await self._uow.deployments.get_by_id_and_tenant(deployment_id, tenant_id)
        if not deployment:
            raise DeploymentNotFoundError(f"Deployment {deployment_id} not found")
        if deployment.container_id:
            await self._docker.remove_container(deployment.container_id)
        await self._uow.deployments.delete(deployment)

    async def sync_status(self, deployment_id: int, tenant_id: int) -> str:
        deployment = await self._uow.deployments.get_by_id_and_tenant(deployment_id, tenant_id)
        if not deployment:
            raise DeploymentNotFoundError(f"Deployment {deployment_id} not found")
        if deployment.container_id:
            live_status = await self._docker.get_container_status(deployment.container_id)
            if live_status:
                deployment.status = live_status
        return deployment.status
