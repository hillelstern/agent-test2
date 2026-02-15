from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ResearchPilot API"
    database_url: str = "sqlite:///./researchpilot.db"
    upload_dir: Path = Path("uploads")
    max_upload_size_mb: int = 15
    allowed_mime_types: tuple[str, ...] = ("application/pdf",)
    chunk_size_words: int = 180

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
