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


class SlugAlreadyExistsError(AppError):
    pass


class DockerOperationError(AppError):
    pass


class InvalidCredentialsError(AppError):
    pass


class InvalidDeploymentStateError(AppError):
    pass


class SiteNotFoundError(AppError):
    pass


class SiteHasNoContentError(AppError):
    """Raised when trying to publish a site that has never been saved."""
    pass
