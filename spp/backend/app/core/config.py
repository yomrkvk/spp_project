from pydantic_settings import BaseSettings
from typing import List
import json


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://spp_user:spp_password@postgres:5432/spp_db"
    redis_url: str = "redis://redis:6379"
    secret_key: str = "change-me-in-production-32chars-min"
    cors_origins: str = '["http://localhost:3000"]'
    redis_ttl: int = 3600

    @property
    def cors_origins_list(self) -> List[str]:
        return json.loads(self.cors_origins)

    class Config:
        env_file = ".env"


settings = Settings()
