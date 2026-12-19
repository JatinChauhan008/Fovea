from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
MB = 1024 * 1024


class Settings(BaseSettings):
    """Runtime configuration, overridable via environment variables or backend/.env."""

    model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".env"), extra="ignore")

    app_name: str = "Fovea"
    database_url: str = f"sqlite:///{BASE_DIR / 'fovea.db'}"
    storage_dir: Path = BASE_DIR / "storage"

    # "development" serves the interactive API docs.
    fovea_env: str = "production"

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # Uploads
    max_upload_mb: float = 40
    # Total space each reader's PDFs and extracted text may take up.
    max_storage_mb: float = 1000
    # How long text extraction may run before the upload is given up on.
    pdf_timeout_seconds: float = 60

    # Reading defaults
    default_wpm: int = 250
    min_wpm: int = 100
    max_wpm: int = 900

    @property
    def is_development(self) -> bool:
        return self.fovea_env.lower() == "development"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return settings
