from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import ai, auth, deployments, sites, tenants
from app.api.v1.deployments import deployment_ws
from app.domain.exceptions import (
    DeploymentNotFoundError,
    DockerOperationError,
    InvalidCredentialsError,
    InvalidDeploymentStateError,
    SiteHasNoContentError,
    SiteNotFoundError,
    SlugAlreadyExistsError,
    TenantAlreadyExistsError,
    TenantNotFoundError,
)

app = FastAPI(
    title="Site Constructor API",
    version="2.0.0",
    description="PaaS platform — automated Docker deployment with multi-tenant subdomain routing",
    redirect_slashes=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(TenantNotFoundError)
async def tenant_not_found_handler(request: Request, exc: TenantNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(TenantAlreadyExistsError)
async def tenant_exists_handler(request: Request, exc: TenantAlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(DeploymentNotFoundError)
async def deployment_not_found_handler(request: Request, exc: DeploymentNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(SlugAlreadyExistsError)
async def slug_exists_handler(request: Request, exc: SlugAlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(InvalidDeploymentStateError)
async def invalid_state_handler(request: Request, exc: InvalidDeploymentStateError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(DockerOperationError)
async def docker_error_handler(request: Request, exc: DockerOperationError):
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(InvalidCredentialsError)
async def invalid_credentials_handler(request: Request, exc: InvalidCredentialsError):
    return JSONResponse(status_code=401, content={"detail": str(exc)})


@app.exception_handler(SiteNotFoundError)
async def site_not_found_handler(request: Request, exc: SiteNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(SiteHasNoContentError)
async def site_no_content_handler(request: Request, exc: SiteHasNoContentError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


app.include_router(auth.router, prefix="/api/v1")
app.include_router(tenants.router, prefix="/api/v1")
app.include_router(deployments.router, prefix="/api/v1")
app.include_router(sites.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")

app.add_api_websocket_route(
    "/api/v1/deployments/{deployment_id}/ws",
    deployment_ws,
    name="deployment_ws",
)


@app.get("/health")
async def health():
    return {"status": "ok"}
