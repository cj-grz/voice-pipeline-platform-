from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/voicepipeline"
    REDIS_URL: str = "redis://localhost:6379/0"
    APP_NAME: str = "voice-pipeline"
    LOG_LEVEL: str = "info"
    MAX_CONCURRENT_CALLS_DEFAULT: int = 50

    model_config = {"env_prefix": ""}
