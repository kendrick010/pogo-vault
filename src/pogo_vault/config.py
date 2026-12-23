from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Environment variables
    api_key: str
    debug: bool = False

    # Application configuration
    supported_video_formats: set[str] = {".mp4", ".mov", ".m4v"}
    workspace_dir: Path = PROJECT_DIR / "tmp"


@lru_cache(maxsize=1)
def get_config() -> Config:
    return Config()
