from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "DevSecure API"
    APP_VERSION: str = "1.0.0"
    ENV: str = "local"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"  # nosec B104
    PORT: int = 8000

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
