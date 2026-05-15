from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    environment: Literal["development", "staging", "production"] = Field("development")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field("INFO")
    data_dir: Path = Field(default_factory=lambda: Path.cwd() / "data")
    cache_dir: Path = Field(default_factory=lambda: Path.cwd() / "cache")
    max_workers: int = Field(4)
    enable_gpu: bool = Field(False)
    telemetry_enabled: bool = Field(False)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
