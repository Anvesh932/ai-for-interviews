"""Central configuration.

Every service address, credential, and API key arrives as an environment
variable and is parsed once into a typed Settings object. The AI stack is
provider-agnostic (see openspec change use-free-ai-providers):

- LLM: any OpenAI-compatible chat endpoint (Groq free tier by default)
- Embeddings: local sentence-transformers by default (keyless, offline);
  OpenAI embeddings selectable via EMBEDDINGS_PROVIDER=openai
- STT: OpenAI-compatible /audio/transcriptions at LLM_BASE_URL (Groq whisper)
- TTS: edge-tts (keyless) by default; Deepgram when configured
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

    # LLM — any OpenAI-compatible chat endpoint. Defaults point at Groq's free
    # tier so the demo runs with one free key (or Ollama locally with none).
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_api_key: str = ""
    llm_model: str = "llama-3.3-70b-versatile"

    # Embeddings — local sentence-transformers by default (keyless). Set
    # EMBEDDINGS_PROVIDER=openai to use OpenAI embeddings instead.
    embeddings_provider: str = "local"  # "local" | "openai"
    embeddings_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_model: str = "text-embedding-3-small"  # used only by the openai path

    # STT — OpenAI-compatible /audio/transcriptions at LLM_BASE_URL.
    stt_model: str = "whisper-large-v3"

    # TTS — edge-tts (keyless) by default; "deepgram" when DEEPGRAM_API_KEY set.
    tts_provider: str = "edge"  # "edge" | "deepgram"
    tts_voice: str = "en-US-AriaNeural"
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
