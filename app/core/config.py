from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = Field(default="Banpay Ghibli Users API")
    api_v1_prefix: str = "/api/v1"
    database_url: str = Field(default="sqlite:///./app.db")
    debug: bool = Field(default=False)
    api_key: str = Field(default="change-me")
    ghibli_api_base_url: str = Field(default="https://ghibliapi.vercel.app")


def get_settings() -> Settings:
    return Settings()
