from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    headless: bool = False
    browser_timeout_ms: int = 20_000
    viewport_width: int = 1280
    viewport_height: int = 800
    dom_stabilization_ms: int = 1500
    artifacts_dir: Path = Path("artifacts")
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
