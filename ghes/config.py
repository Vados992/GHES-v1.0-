from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GHES_", env_file=".env", extra="ignore")
    env: str = "development"
    database_url: str = "sqlite:///./ghes.db"
    api_key: str = "development-only-change-me"
    api_keys_json: str = ""
    request_timeout: float = 20.0

settings = Settings()
