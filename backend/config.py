# backend/config.py
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    exim_api_key: str
    backend_url: str = "http://localhost:8000"
    db_path: str = "./portfolio.db"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).parent.parent / ".env"),
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
