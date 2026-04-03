import os
from functools import lru_cache

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Finance Tracker API"
    database_url: str = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL_NON_POOLING")
        or os.getenv("POSTGRES_URL")
        or "sqlite:///./finance_tracker.db"
    )
    api_prefix: str = "/api"


@lru_cache
def get_settings() -> Settings:
    return Settings()
