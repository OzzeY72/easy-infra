from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_tenant, get_uow
from app.commands.tenant.update_tenant import UpdateTenantCommand
from app.commands.tenant.update_tenant import handle as update_handle
from app.domain.exceptions import TenantNotFoundError
from app.domain.models.tenant import Tenant
from app.infrastructure.database.unit_of_work import UnitOfWork
from app.queries.tenant.get_tenant import GetTenantQuery
from app.queries.tenant.get_tenant import handle as get_handle
from app.schemas.tenant import TenantResponse, TenantUpdate

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.get("/me", response_model=TenantResponse)
async def get_me(current_tenant: Tenant = Depends(get_current_tenant)):
    return current_tenant


@router.patch("/me", response_model=TenantResponse)
async def update_me(
    body: TenantUpdate,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        await update_handle(
            UpdateTenantCommand(
                tenant_id=current_tenant.id,
                name=body.name,
                is_active=body.is_active,
            ),
            uow,
        )
    except TenantNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    uow2 = UnitOfWork(uow._session_factory)
    result = await get_handle(GetTenantQuery(tenant_id=current_tenant.id), uow2)
    return result
