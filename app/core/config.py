# app/core/config.py
from functools import lru_cache
from typing import Optional

from dotenv import load_dotenv
from pydantic_settings import BaseSettings  # <-- v2 import

# load .env before Settings is constructed
load_dotenv()


class Settings(BaseSettings):
    # app
    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8000

    # logger service (test server)
    LOGGER_BASE_URL: str
    LOGGER_CLIENT_ID: str
    LOGGER_CLIENT_SECRET: str
    LOGGER_ACCESS_TOKEN: str

    # url shortener config
    URL_CODE_LENGTH: int = 6
    DEFAULT_VALIDITY_MINUTES: int = 30

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
