import asyncio

from app.core.config import settings
from app.domain.models.deployment import DeploymentStatus
from app.infrastructure.database.session import session_factory
from app.infrastructure.database.unit_of_work import UnitOfWork
from app.infrastructure.docker.client import DockerClient
from app.infrastructure.docker.traefik import build_traefik_labels
from app.infrastructure.websocket.manager import ws_manager


async def _set_status(
    deployment_id: int,
    status: str,
    error: str | None = None,
    container_id: str | None = None,
) -> None:
    async with UnitOfWork(session_factory) as uow:
        dep = await uow.deployments.get_by_id(deployment_id)
        if dep:
            dep.status = status
            if error is not None:
                dep.error_message = error
            if container_id is not None:
                dep.container_id = container_id
        await uow.commit()

    event: dict = {"deploymentId": deployment_id, "status": status}
    if error:
        event["error"] = error
    await ws_manager.broadcast(deployment_id, event)


async def build_and_deploy_site(site_id: int, deployment_id: int) -> None:
    docker = DockerClient()

    # fetch site content
    async with UnitOfWork(session_factory) as uow:
        site = await uow.sites.get_by_id(site_id)
        if not site:
            await _set_status(deployment_id, DeploymentStatus.FAILED, error="Site not found")
            return
        html = site.html or ""
        css = site.css or ""
        slug = site.slug
        memory_limit = None
        cpu_limit = None

        dep = await uow.deployments.get_by_id(deployment_id)
        if dep:
            memory_limit = dep.memory_limit
            cpu_limit = dep.cpu_limit

    image_tag = f"site-{slug}:latest"
    container_name = f"tenant-{slug}"
    subdomain = f"{slug}.{settings.base_domain}"

    await _set_status(deployment_id, DeploymentStatus.QUEUED)
    await asyncio.sleep(0.2)

    await _set_status(deployment_id, DeploymentStatus.BUILDING)
    try:
        await docker.build_image(tag=image_tag, html=html, css=css)
    except Exception as e:
        await _set_status(deployment_id, DeploymentStatus.FAILED, error=str(e))
        return

    await _set_status(deployment_id, DeploymentStatus.DEPLOYING)
    labels = build_traefik_labels(subdomain=subdomain, container_name=container_name)
    try:
        cid = await docker.run_container(
            image=image_tag,
            name=container_name,
            env={},
            labels=labels,
            network=settings.docker_network,
            memory_limit=memory_limit,
            cpu_limit=cpu_limit,
        )
    except Exception as e:
        await _set_status(deployment_id, DeploymentStatus.FAILED, error=str(e))
        return

    await _set_status(deployment_id, DeploymentStatus.RUNNING, container_id=cid)


async def rebuild_and_redeploy_site(site_id: int, deployment_id: int) -> None:
    docker = DockerClient()

    async with UnitOfWork(session_factory) as uow:
        dep = await uow.deployments.get_by_id(deployment_id)
        old_container_id = dep.container_id if dep else None

    if old_container_id:
        await docker.stop_container(old_container_id)
        await docker.remove_container(old_container_id)

    async with UnitOfWork(session_factory) as uow:
        dep = await uow.deployments.get_by_id(deployment_id)
        if dep:
            dep.container_id = None
        await uow.commit()

    await build_and_deploy_site(site_id, deployment_id)
