"""Central configuration.

Every service address, credential, and API key arrives as an environment
variable and is parsed once into a typed Settings object. Anything that only
matters to an AI feature (OpenAI, Deepgram keys) is optional here: the skeleton
must run without them, but AI routes fail loudly at point of use if a required
key is missing — see app/core/ai_config.py when those features land.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # MySQL
    mysql_host: str = "mysql"
    mysql_port: int = 3306
    mysql_database: str = "ai_interviews"
    mysql_user: str = "app"
    mysql_password: str = ""

    # ChromaDB
    chroma_host: str = "chroma"
    chroma_port: int = 8000

    # HTTP
    cors_origins: str = "http://localhost:3000"

    # AI providers (optional until AI features are enabled)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    deepgram_api_key: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def mysql_url(self) -> str:
        return (
            f"mysql+asyncmy://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"
        )

    @property
    def chroma_http_url(self) -> str:
        return f"http://{self.chroma_host}:{self.chroma_port}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
