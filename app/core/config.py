
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "QueryMind AI"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Main application database
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "querymind_db"
    DB_USER: str = "querymind_app"
    DB_PASSWORD: str

    # Read-only database connection for AI-generated SQL
    READONLY_DB_USER: str = "querymind_readonly"
    READONLY_DB_PASSWORD: str

    # Gemini configuration
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-4-hydrogen"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
