from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import auth, deployments, tenants
from app.domain.exceptions import (
    AppError,
    DeploymentNotFoundError,
    DockerOperationError,
    InvalidCredentialsError,
    TenantAlreadyExistsError,
    TenantNotFoundError,
)

app = FastAPI(
    title="Site Constructor API",
    version="1.0.0",
    description="PaaS platform for automated Docker container deployment with multi-tenant subdomain routing",
    # prevent 307 redirects on missing trailing slashes — Axios does not re-POST after a redirect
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


@app.exception_handler(DockerOperationError)
async def docker_error_handler(request: Request, exc: DockerOperationError):
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(InvalidCredentialsError)
async def invalid_credentials_handler(request: Request, exc: InvalidCredentialsError):
    return JSONResponse(status_code=401, content={"detail": str(exc)})


app.include_router(auth.router, prefix="/api/v1")
app.include_router(tenants.router, prefix="/api/v1")
app.include_router(deployments.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok"}
