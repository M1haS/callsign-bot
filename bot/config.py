from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    bot_token: str = "TEST_TOKEN"
    codename_api_url: str = "http://localhost:8000"
    haunted_api_url: str = "http://localhost:8001"
    rate_limit_seconds: int = 3
    default_namespace: str = "telegram"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
