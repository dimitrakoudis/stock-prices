from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DATABASE_", extra="allow")

    host: str = "localhost"
    port: int = 5432
    user: str
    password: str
    name: str

    @property
    def url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.user}:"
            f"{self.password}@{self.host}:"
            f"{self.port}/{self.name}"
        )


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_nested_delimiter="_", extra="allow")

    debug: bool = False
    database: DatabaseSettings


@lru_cache()
def get_settings() -> Settings:
    return Settings()
