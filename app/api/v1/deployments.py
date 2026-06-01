from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, status

from app.api.deps import get_current_tenant, get_uow
from app.commands.deployment.create_deployment import CreateDeploymentCommand
from app.commands.deployment.create_deployment import handle as create_handle
from app.commands.deployment.delete_deployment import DeleteDeploymentCommand
from app.commands.deployment.delete_deployment import handle as delete_handle
from app.commands.deployment.restart_deployment import RestartDeploymentCommand
from app.commands.deployment.restart_deployment import handle as restart_handle
from app.commands.deployment.stop_deployment import StopDeploymentCommand
from app.commands.deployment.stop_deployment import handle as stop_handle
from app.core.security import decode_token
from app.domain.exceptions import (
    DeploymentNotFoundError,
    InvalidDeploymentStateError,
    SlugAlreadyExistsError,
)
from app.domain.models.tenant import Tenant
from app.infrastructure.database.session import session_factory
from app.infrastructure.database.unit_of_work import UnitOfWork
from app.infrastructure.websocket.manager import ws_manager
from app.queries.deployment.get_deployment import GetDeploymentQuery
from app.queries.deployment.get_deployment import handle as get_handle
from app.queries.deployment.list_deployments import ListDeploymentsQuery
from app.queries.deployment.list_deployments import handle as list_handle
from app.schemas.deployment import DeploymentCreate, DeploymentCreateResponse, DeploymentResponse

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


@router.post("", response_model=DeploymentCreateResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_deployment(
    body: DeploymentCreate,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        deployment_id = await create_handle(
            CreateDeploymentCommand(
                tenant_id=current_tenant.id,
                slug=body.slug,
                image=body.image,
                env_vars=body.env_vars,
                memory_limit=body.memory_limit,
                cpu_limit=body.cpu_limit,
            ),
            uow,
        )
    except SlugAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    return DeploymentCreateResponse(id=deployment_id, status="PENDING")


@router.post("/{deployment_id}/stop", status_code=status.HTTP_202_ACCEPTED)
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
    except InvalidDeploymentStateError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    return {"detail": "stop requested"}


@router.post("/{deployment_id}/restart", status_code=status.HTTP_202_ACCEPTED)
async def restart_deployment(
    deployment_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        await restart_handle(
            RestartDeploymentCommand(deployment_id=deployment_id, tenant_id=current_tenant.id), uow
        )
    except DeploymentNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except InvalidDeploymentStateError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    return {"detail": "restart requested"}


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


async def deployment_ws(websocket: WebSocket, deployment_id: int, token: str = ""):
    # authenticate via query-param token (Bearer header is not available for WS)
    tenant_id_str = decode_token(token)
    if not tenant_id_str:
        await websocket.close(code=4001)
        return

    try:
        tenant_id = int(tenant_id_str)
    except ValueError:
        await websocket.close(code=4001)
        return

    # verify the deployment belongs to this tenant
    async with UnitOfWork(session_factory) as uow:
        dep = await uow.deployments.get_by_id_and_tenant(deployment_id, tenant_id)
    if not dep:
        await websocket.close(code=4004)
        return

    await ws_manager.connect(deployment_id, websocket)
    try:
        await websocket.send_json({"deploymentId": deployment_id, "status": dep.status})
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(deployment_id, websocket)
