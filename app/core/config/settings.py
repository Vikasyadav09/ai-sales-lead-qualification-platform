from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str
    environment: str

    database_url: str

    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    gemini_api_key: str
    gemini_model: str


    redis_host: str
    redis_port: int
    redis_db: int

    celery_broker_url: str
    celery_result_backend: str
    USE_MOCK_AI: bool = False
    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()