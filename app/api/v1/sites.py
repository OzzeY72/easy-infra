from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_tenant, get_uow
from app.commands.site.create_site import CreateSiteCommand, handle as create_handle
from app.commands.site.delete_site import DeleteSiteCommand, handle as delete_handle
from app.commands.site.publish_site import PublishSiteCommand, handle as publish_handle
from app.commands.site.save_site import SaveSiteCommand, handle as save_handle
from app.domain.exceptions import (
    SiteHasNoContentError,
    SiteNotFoundError,
    SlugAlreadyExistsError,
)
from app.domain.models.tenant import Tenant
from app.infrastructure.database.unit_of_work import UnitOfWork
from app.queries.site.get_site import GetSiteQuery, handle as get_handle
from app.queries.site.list_sites import ListSitesQuery, handle as list_handle
from app.schemas.deployment import DeploymentCreateResponse
from app.schemas.site import SiteCreate, SiteListResponse, SiteResponse, SiteSave

router = APIRouter(prefix="/sites", tags=["sites"])


@router.get("", response_model=list[SiteListResponse])
async def list_sites(
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    return await list_handle(ListSitesQuery(tenant_id=current_tenant.id), uow)


@router.get("/{site_id}", response_model=SiteResponse)
async def get_site(
    site_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    site = await get_handle(GetSiteQuery(site_id=site_id, tenant_id=current_tenant.id), uow)
    if not site:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Site not found")
    return site


@router.post("", response_model=SiteListResponse, status_code=status.HTTP_201_CREATED)
async def create_site(
    body: SiteCreate,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        site_id = await create_handle(
            CreateSiteCommand(tenant_id=current_tenant.id, name=body.name, slug=body.slug),
            uow,
        )
    except SlugAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    uow2 = UnitOfWork(uow._session_factory)
    site = await get_handle(GetSiteQuery(site_id=site_id, tenant_id=current_tenant.id), uow2)
    return site


@router.put("/{site_id}", response_model=SiteListResponse)
async def save_site(
    site_id: int,
    body: SiteSave,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        await save_handle(
            SaveSiteCommand(
                site_id=site_id,
                tenant_id=current_tenant.id,
                grapes_data=body.grapes_data,
                html=body.html,
                css=body.css,
            ),
            uow,
        )
    except SiteNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    uow2 = UnitOfWork(uow._session_factory)
    return await get_handle(GetSiteQuery(site_id=site_id, tenant_id=current_tenant.id), uow2)


@router.post("/{site_id}/publish", response_model=DeploymentCreateResponse, status_code=status.HTTP_202_ACCEPTED)
async def publish_site(
    site_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        result = await publish_handle(
            PublishSiteCommand(site_id=site_id, tenant_id=current_tenant.id),
            uow,
        )
    except SiteNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except SiteHasNoContentError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    return result


@router.delete("/{site_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_site(
    site_id: int,
    current_tenant: Tenant = Depends(get_current_tenant),
    uow: UnitOfWork = Depends(get_uow),
):
    try:
        await delete_handle(
            DeleteSiteCommand(site_id=site_id, tenant_id=current_tenant.id), uow
        )
    except SiteNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
