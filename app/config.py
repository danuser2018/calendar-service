from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    LOG_LEVEL: str = "INFO"
    DATA_DIR: str = "/app/data"
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
