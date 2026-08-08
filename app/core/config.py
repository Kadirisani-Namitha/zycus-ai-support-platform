import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application Settings using Pydantic BaseSettings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    APP_NAME: str = "Zycus AI Support & TAM Intelligence Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # OpenAI API Settings
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Data Settings
    DATA_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
    TICKETS_FILE: str = "tickets.json"
    ACCOUNTS_FILE: str = "accounts.json"
    KB_DIR: str = "kb"
    FAISS_INDEX_PATH: str = os.path.join(DATA_DIR, "faiss_index")

    # Reference Date for 90-day ticket window (Max date in dataset)
    REFERENCE_DATE: str = "2026-05-22"

    # Logging
    LOG_LEVEL: str = "INFO"


settings = Settings()
