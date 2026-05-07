import os
from typing import Optional


class Settings:
    APP_NAME: str = "Label Studio Data Processor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "100 * 1024 * 1024"))

    settings = None

    @classmethod
    def get(cls) -> "Settings":
        if cls.settings is None:
            cls.settings = cls()
        return cls.settings


def get_settings() -> Settings:
    return Settings.get()
