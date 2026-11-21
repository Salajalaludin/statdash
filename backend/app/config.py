from pathlib import Path
from tempfile import gettempdir

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "StatDash API"
    app_version: str = "1.0.1"
    max_upload_mb: int = 25
    max_rows: int = 100_000
    max_columns: int = 150
    preview_rows: int = 100
    session_minutes: int = 30
    cleanup_interval_seconds: int = 60
    max_uncompressed_mb: int = 200
    datetime_confidence: float = 0.85
    max_correlation_columns: int = 30
    session_dir: Path = Path(gettempdir()) / "statdash-sessions"
    cors_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_prefix="STATDASH_", env_file=Path(__file__).resolve().parent.parent / ".env", extra="ignore")


settings = Settings()
