from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_tenant, get_uow
from app.commands.deployment.create_deployment import CreateDeploymentCommand
from app.commands.deployment.create_deployment import handle as create_handle
from app.commands.deployment.delete_deployment import DeleteDeploymentCommand
from app.commands.deployment.delete_deployment import handle as delete_handle
from app.commands.deployment.stop_deployment import StopDeploymentCommand
from app.commands.deployment.stop_deployment import handle as stop_handle
from app.domain.exceptions import DeploymentNotFoundError, DockerOperationError
from app.domain.models.tenant import Tenant
from app.infrastructure.database.unit_of_work import UnitOfWork
from app.queries.deployment.get_deployment import GetDeploymentQuery
from app.queries.deployment.get_deployment import handle as get_handle
from app.queries.deployment.list_deployments import ListDeploymentsQuery
from app.queries.deployment.list_deployments import handle as list_handle
from app.schemas.deployment import DeploymentCreate, DeploymentResponse

router = APIRouter(prefix="/deployments", tags=["deployments"])


@router.get("", response_model=list[DeploymentResponse])
async def list_deployments(
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    return await list_handle(ListDeploymentsQuery(tenant_id=current_tenant.id), uow)


@router.get("/{deployment_id}", response_model=DeploymentResponse)
async def get_deployment(
    deployment_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    deployment = await get_handle(
        GetDeploymentQuery(deployment_id=deployment_id, tenant_id=current_tenant.id), uow
    )
    if not deployment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deployment not found")
    return deployment


@router.post("", response_model=DeploymentResponse, status_code=status.HTTP_201_CREATED)
async def create_deployment(
    body: DeploymentCreate,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        deployment_id = await create_handle(
            CreateDeploymentCommand(
                tenant_id=current_tenant.id,
                image=body.image,
                env_vars=body.env_vars,
                memory_limit=body.memory_limit,
                cpu_limit=body.cpu_limit,
            ),
            uow,
        )
    except DockerOperationError as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    uow2 = UnitOfWork(uow._session_factory)
    return await get_handle(
        GetDeploymentQuery(deployment_id=deployment_id, tenant_id=current_tenant.id), uow2
    )


@router.post("/{deployment_id}/stop", status_code=status.HTTP_204_NO_CONTENT)
async def stop_deployment(
    deployment_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        await stop_handle(
            StopDeploymentCommand(deployment_id=deployment_id, tenant_id=current_tenant.id), uow
        )
    except DeploymentNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{deployment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_deployment(
    deployment_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        await delete_handle(
            DeleteDeploymentCommand(deployment_id=deployment_id, tenant_id=current_tenant.id), uow
        )
    except DeploymentNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
