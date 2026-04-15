from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "QuantSaaS"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./quant_saas.db"

    # JWT
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Redis / Celery
    REDIS_URL: Optional[str] = "redis://localhost:6379/0"
    CELERY_BROKER_URL: Optional[str] = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: Optional[str] = "redis://localhost:6379/1"

    # Frontend / CORS
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    # Execution limits
    EXECUTION_TIMEOUT_SECONDS: int = 10
    EXECUTION_MEMORY_MB: int = 256
    EXECUTION_OUTPUT_LIMIT_CHARS: int = 8000

    # Demo seed
    SEED_DEMO_DATA: bool = True
    DEMO_USERNAME: str = "demo"
    DEMO_EMAIL: str = "demo@quantsaas.local"
    DEMO_PASSWORD: str = "demo123456"

    class Config:
        env_file = ".env"

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.FRONTEND_ORIGIN.split(",") if origin.strip()]

    @property
    def async_database_url(self) -> str:
        if self.DATABASE_URL.startswith("sqlite:///"):
            return self.DATABASE_URL.replace("sqlite:///", "sqlite+aiosqlite:///")
        if self.DATABASE_URL.startswith("postgresql://"):
            return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
        return self.DATABASE_URL

    @property
    def sync_database_url(self) -> str:
        if self.DATABASE_URL.startswith("sqlite+aiosqlite:///"):
            return self.DATABASE_URL.replace("sqlite+aiosqlite:///", "sqlite:///")
        if self.DATABASE_URL.startswith("postgresql+asyncpg://"):
            return self.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql+psycopg://")
        if self.DATABASE_URL.startswith("postgresql://"):
            return self.DATABASE_URL.replace("postgresql://", "postgresql+psycopg://")
        return self.DATABASE_URL


settings = Settings()
