from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    log_level: str = "INFO"
    database_url: str = "postgresql+asyncpg://orchestrator:local-dev-password@localhost:5432/orchestrator"
    redis_url: str = "redis://localhost:6379/0"
    default_context_budget: int = 4096
    tool_timeout_seconds: float = 3.0
    tool_retries: int = 1

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()

