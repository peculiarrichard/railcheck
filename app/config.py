from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = (
        "postgresql+asyncpg://railcheck:railcheck@localhost:5432/railcheck"
    )
    rate_limit_window_seconds: int = 30


settings = Settings()
