from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://app:app@localhost:5432/kitchen_sync"
    redis_url: str = "redis://localhost:6379/0"

    # Sliding session expiry per customer table session (minutes)
    session_idle_timeout_minutes: int = 120
    session_hard_cap_minutes: int = 240

    cors_origins: list[str] = ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
