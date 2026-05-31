from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_token
from app.domain.models.tenant import Tenant
from app.infrastructure.database.session import session_factory
from app.infrastructure.database.unit_of_work import UnitOfWork

_bearer = HTTPBearer()


async def get_uow() -> UnitOfWork:
    return UnitOfWork(session_factory)


async def get_current_tenant(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    uow: UnitOfWork = Depends(get_uow),
) -> Tenant:
    tenant_id_str = decode_token(credentials.credentials)
    if tenant_id_str is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    try:
        tenant_id = int(tenant_id_str)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    async with uow:
        tenant = await uow.tenants.get_by_id(tenant_id)

    if not tenant or tenant.is_deleted or not tenant.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Tenant not found or inactive")

    return tenant
