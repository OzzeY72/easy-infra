import re

from app.domain.exceptions import (
    DeploymentNotFoundError,
    InvalidDeploymentStateError,
    SlugAlreadyExistsError,
    TenantNotFoundError,
)
from app.domain.models.deployment import Deployment, DeploymentStatus
from app.infrastructure.database.unit_of_work import UnitOfWork
from app.infrastructure.docker.client import DockerClient

_SLUG_RE = re.compile(r"^[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?$")


def _validate_slug(slug: str) -> None:
    if not _SLUG_RE.match(slug):
        raise ValueError(
            f"Invalid slug '{slug}': must be lowercase alphanumeric with hyphens, max 63 chars"
        )


class DeploymentService:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def create(
        self,
        tenant_id: int,
        slug: str,
        image: str,
        env_vars: dict[str, str],
        memory_limit: str | None = None,
        cpu_limit: float | None = None,
    ) -> int:
        tenant = await self._uow.tenants.get_by_id(tenant_id)
        if not tenant:
            raise TenantNotFoundError(f"Tenant {tenant_id} not found")

        _validate_slug(slug)

        if await self._uow.deployments.get_by_slug(slug):
            raise SlugAlreadyExistsError(f"Slug '{slug}' is already in use")

        deployment = Deployment(
            tenant_id=tenant_id,
            slug=slug,
            image=image,
            env_vars=env_vars,
            status=DeploymentStatus.PENDING,
            memory_limit=memory_limit,
            cpu_limit=cpu_limit,
        )
        await self._uow.deployments.add(deployment)
        await self._uow._session.flush()
        return deployment.id

    async def stop(self, deployment_id: int, tenant_id: int) -> None:
        deployment = await self._uow.deployments.get_by_id_and_tenant(deployment_id, tenant_id)
        if not deployment:
            raise DeploymentNotFoundError(f"Deployment {deployment_id} not found")
        if deployment.status not in (DeploymentStatus.RUNNING,):
            raise InvalidDeploymentStateError(
                f"Cannot stop a deployment with status '{deployment.status}'"
            )
        deployment.status = DeploymentStatus.STOP_REQUESTED

    async def mark_stopped(self, deployment_id: int, tenant_id: int) -> None:
        deployment = await self._uow.deployments.get_by_id_and_tenant(deployment_id, tenant_id)
        if deployment:
            deployment.status = DeploymentStatus.STOPPED

    async def request_restart(self, deployment_id: int, tenant_id: int) -> None:
        deployment = await self._uow.deployments.get_by_id_and_tenant(deployment_id, tenant_id)
        if not deployment:
            raise DeploymentNotFoundError(f"Deployment {deployment_id} not found")
        if deployment.status not in (DeploymentStatus.RUNNING, DeploymentStatus.STOPPED, DeploymentStatus.FAILED):
            raise InvalidDeploymentStateError(
                f"Cannot restart a deployment with status '{deployment.status}'"
            )
        deployment.status = DeploymentStatus.RESTART_REQUESTED
        deployment.error_message = None

    async def delete(self, deployment_id: int, tenant_id: int) -> None:
        deployment = await self._uow.deployments.get_by_id_and_tenant(deployment_id, tenant_id)
        if not deployment:
            raise DeploymentNotFoundError(f"Deployment {deployment_id} not found")
        if deployment.container_id:
            docker = DockerClient()
            await docker.remove_container(deployment.container_id)
        await self._uow.deployments.delete(deployment)
