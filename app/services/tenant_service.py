from datetime import datetime, timezone

from app.core.security import hash_password, verify_password
from app.domain.exceptions import (
    InvalidCredentialsError,
    TenantAlreadyExistsError,
    TenantInactiveError,
    TenantNotFoundError,
)
from app.domain.models.tenant import Tenant
from app.infrastructure.database.unit_of_work import UnitOfWork


class TenantService:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def register(self, slug: str, name: str, email: str, password: str) -> int:
        if await self._uow.tenants.get_by_slug(slug):
            raise TenantAlreadyExistsError(f"Slug '{slug}' is already taken")
        if await self._uow.tenants.get_by_email(email):
            raise TenantAlreadyExistsError(f"Email '{email}' is already registered")

        tenant = Tenant(
            slug=slug,
            name=name,
            email=email,
            hashed_password=hash_password(password),
        )
        await self._uow.tenants.add(tenant)
        await self._uow._session.flush()
        return tenant.id

    async def authenticate(self, email: str, password: str) -> Tenant:
        tenant = await self._uow.tenants.get_by_email(email)
        if not tenant or not verify_password(password, tenant.hashed_password):
            raise InvalidCredentialsError("Invalid email or password")
        if not tenant.is_active:
            raise TenantInactiveError("Account is disabled")
        return tenant

    async def deactivate(self, tenant_id: int) -> None:
        tenant = await self._uow.tenants.get_by_id(tenant_id)
        if not tenant:
            raise TenantNotFoundError(f"Tenant {tenant_id} not found")
        tenant.is_active = False

    async def soft_delete(self, tenant_id: int) -> None:
        tenant = await self._uow.tenants.get_by_id(tenant_id)
        if not tenant:
            raise TenantNotFoundError(f"Tenant {tenant_id} not found")
        tenant.deleted_at = datetime.now(timezone.utc)
