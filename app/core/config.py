from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent.parent  #
class Settings(BaseSettings):
    PROJECT_NAME: str = "Multi-Agent Code Auditor"
    API_V1_STR: str = "/api/v1"

    GOOGLE_API_KEY : str
    GEMINI_MODEL: str = "/api/v1"
    GEMINI_TEMPERATURE: float = 0.0

    DATABASE_URL: str = "sqlite:///./app.db"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
settings = Settings() # type: ignore