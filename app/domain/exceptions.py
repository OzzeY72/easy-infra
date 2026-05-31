class AppError(Exception):
    """Base application error."""


class TenantNotFoundError(AppError):
    pass


class TenantAlreadyExistsError(AppError):
    pass


class TenantInactiveError(AppError):
    pass


class DeploymentNotFoundError(AppError):
    pass


class DeploymentAlreadyExistsError(AppError):
    pass


class DockerOperationError(AppError):
    pass


class InvalidCredentialsError(AppError):
    pass
