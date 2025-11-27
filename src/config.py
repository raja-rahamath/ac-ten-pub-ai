from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Server
    port: int = 8002
    host: str = "0.0.0.0"
    debug: bool = False

    # Anthropic
    anthropic_api_key: str = ""

    # Database (for tenant public info)
    database_url: str = "postgresql://agentcare:agentcare_dev_password@localhost:5433/agentcare"

    # Product Admin API
    product_api_url: str = "http://localhost:4000"

    # CORS
    cors_origins: str = "http://localhost:3003"

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
