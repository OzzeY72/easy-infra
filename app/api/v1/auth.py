from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_uow
from app.commands.tenant.create_tenant import CreateTenantCommand
from app.commands.tenant.create_tenant import handle as create_handle
from app.core.security import create_access_token
from app.domain.exceptions import InvalidCredentialsError, TenantAlreadyExistsError, TenantInactiveError
from app.infrastructure.database.unit_of_work import UnitOfWork
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.tenant import TenantRegister, TenantResponse
from app.services.tenant_service import TenantService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
async def register(body: TenantRegister, uow: UnitOfWork = Depends(get_uow)):
    try:
        tenant_id = await create_handle(
            CreateTenantCommand(
                slug=body.slug,
                name=body.name,
                email=body.email,
                password=body.password,
            ),
            uow,
        )
    except TenantAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    uow2 = UnitOfWork(uow._session_factory)
    async with uow2:
        tenant = await uow2.tenants.get_by_id(tenant_id)
    return tenant


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, uow: UnitOfWork = Depends(get_uow)):
    try:
        async with uow:
            service = TenantService(uow)
            tenant = await service.authenticate(body.email, body.password)
    except (InvalidCredentialsError, TenantInactiveError) as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    token = create_access_token(str(tenant.id))
    return TokenResponse(access_token=token)
