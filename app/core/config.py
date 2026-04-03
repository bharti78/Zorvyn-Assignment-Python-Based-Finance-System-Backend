import os
from functools import lru_cache

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Finance Tracker API"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./finance_tracker.db")
    api_prefix: str = "/api"
    port: int = int(os.getenv("PORT", "8000"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
