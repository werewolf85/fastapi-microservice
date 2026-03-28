import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///data/tasks.db"
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    DEFAULT_FROM_EMAIL: str = "noreply@example.com"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()