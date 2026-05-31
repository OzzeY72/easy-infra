from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    base_domain: str
    secret_key: str
    docker_network: str = "traefik-net"
    debug: bool = False
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 days
    algorithm: str = "HS256"
    db_password: str | None = None

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
