

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg://thinh:123456@localhost:5433/social_automation"
    REDIS_URL: str = "redis://localhost:6379/0"

    JWT_SECRET: str = "change_this_super_secret_key"  # sẽ bị override bởi .env
    JWT_ALG: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    FB_GRAPH_VERSION: str = "v23.0"
    FB_APP_ID: str = ""
    FB_APP_SECRET: str = ""
    FB_REDIRECT_URI: str = "http://localhost:8000/facebook/callback"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()
