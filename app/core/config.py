import logging
from pathlib import Path

from pydantic import Field, PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


APP_ROOT = Path(__file__).resolve().parents[2]


class EnvSettings(BaseSettings):
    """公共配置，从项目根目录的 .env 文件读取设置。"""

    model_config = SettingsConfigDict(
        env_file=(APP_ROOT / ".env",),
        env_file_encoding="utf-8",
        extra="ignore",
    )


class AppSettings(EnvSettings):
    """应用相关设置。"""

    name: str = Field(alias="APP_NAME")
    host: str = Field(alias="APP_HOST", default="127.0.0.1")
    port: int = Field(alias="APP_PORT", default=8001)
    debug: bool = Field(
        alias="APP_DEBUG",
        default=True,
        description="是否开启 FastAPI 的 DEBUG 模式",
    )


class DatabaseSettings(EnvSettings):
    host: str = Field(alias="DB_HOST", default="127.0.0.1")
    port: int = Field(alias="DB_PORT", default=3306)
    name: str = Field(alias="DB_NAME", default="insurance")
    user: str = Field(alias="DB_USER", default="root")
    password: str = Field(alias="DB_PASSWORD", default="itcast321bca")

    @computed_field
    @property
    def url(self)->str:
        return PostgresDsn.build(
            scheme="postgres+asyncpg",
            host=self.host,
            port=self.port,
            username=self.user,
            password=self.password
        ).encoded_string()

class LoggingSettings(EnvSettings):
    level: int = Field(alias="LOG_LEVEL", default=logging.INFO)

class Settings(EnvSettings):
    app: AppSettings = Field(default_factory=AppSettings)
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)

settings = Settings()