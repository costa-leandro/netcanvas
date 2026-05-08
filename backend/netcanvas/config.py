from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql+asyncpg://netcanvas:netcanvas@localhost:5432/netcanvas"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Security
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:8080"]

    # App
    environment: str = "development"
    debug: bool = False

    # Single-tenant v1 — every row uses this org ID
    default_organization_id: str = "00000000-0000-0000-0000-000000000001"


settings = Settings()
