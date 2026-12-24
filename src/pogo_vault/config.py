from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_DIR = Path(__file__).resolve().parents[2]


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Environment variables
    groq_api_key: SecretStr
    groq_model: str = "openai/gpt-oss-20b"

    # Application configuration
    supported_video_formats: set[str] = {".mp4", ".mov", ".m4v"}
    workspace_dir: Path = PROJECT_DIR / "tmp"


@lru_cache(maxsize=1)
def get_config() -> Config:
    return Config()
