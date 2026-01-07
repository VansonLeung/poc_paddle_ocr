"""Application configuration using Pydantic settings."""

from pathlib import Path

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = Field(
        default="sqlite:///data/app.db",
        description="Database connection URL"
    )

    # Logging
    log_level: str = Field(
        default="DEBUG",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    log_file: str = Field(
        default="data/logs/app.log",
        description="Path to log file"
    )

    # Storage
    upload_dir: str = Field(
        default="data/uploads",
        description="Directory for uploaded files"
    )
    results_dir: str = Field(
        default="data/results",
        description="Directory for processing results"
    )
    max_file_size: int = Field(
        default=10_485_760,  # 10MB
        description="Maximum file size in bytes"
    )

    # PaddleOCR
    paddleocr_use_gpu: bool = Field(
        default=False,
        description="Whether to use GPU for PaddleOCR processing"
    )
    paddleocr_lang: str = Field(
        default="en",
        description="Language for PaddleOCR"
    )

    # API
    app_name: str = Field(
        default="Paddle OCR/VL POC Platform",
        description="Application name"
    )
    api_v1_str: str = Field(
        default="/api/v1",
        description="API v1 prefix"
    )
    api_host: str = Field(
        default="0.0.0.0",
        description="API server host"
    )
    api_port: int = Field(
        default=8000,
        description="API server port"
    )
    backend_cors_origins: list[str] = Field(
        default=["http://localhost:5173"],
        description="Allowed CORS origins"
    )

    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        case_sensitive = False

    @computed_field
    @property
    def upload_path(self) -> Path:
        """Get upload directory as Path object."""
        return Path(self.upload_dir)

    @computed_field
    @property
    def results_path(self) -> Path:
        """Get results directory as Path object."""
        return Path(self.results_dir)

    @computed_field
    @property
    def log_path(self) -> Path:
        """Get log file path as Path object."""
        return Path(self.log_file)

    def ensure_directories(self) -> None:
        """Ensure all required directories exist."""
        self.upload_path.mkdir(parents=True, exist_ok=True)
        self.results_path.mkdir(parents=True, exist_ok=True)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()

# Ensure directories exist on import
settings.ensure_directories()
