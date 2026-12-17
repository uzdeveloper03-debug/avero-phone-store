from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./avero_dev.db"
    secret_key: str = "development-only-change-me"
    bot_token: str = ""
    admin_telegram_ids: str = ""
    admin_api_token: str = ""
    cors_origins: str = "http://localhost:5173"
    tolovgo_api_key: str = ""
    tolovgo_mode: str = "test"
    tolovgo_webhook_secret: str = ""
    public_api_url: str = ""
    webapp_url: str = ""
    support_url: str = ""
    passport_encryption_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def admin_ids(self) -> set[int]:
        return {int(x.strip()) for x in self.admin_telegram_ids.split(",") if x.strip().isdigit()}

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


def get_database_url() -> str:
    """Normalize Railway's PostgreSQL URL to the installed psycopg 3 driver."""
    url = get_settings().database_url.strip()
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]
    return url
