from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Hotel DSS API"
    environment: str = "development"
    api_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:3000"
    project_root: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[4])
    serving_mode: str = "local"  # local or remote
    cancellation_service_url: str = "http://cancellation-model:3001"
    occupancy_service_url: str = "http://occupancy-model:3002"
    audit_db_path: Path | None = None
    mlflow_tracking_uri: str | None = None

    @property
    def artifact_root(self) -> Path:
        return self.project_root / "artifacts"

    @property
    def data_root(self) -> Path:
        return self.project_root / "data"

    @property
    def config_root(self) -> Path:
        return self.project_root / "configs"

    @property
    def audit_path(self) -> Path:
        return self.audit_db_path or (self.project_root / "runtime" / "audit.sqlite3")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
