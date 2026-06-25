"""
Centralized configuration using Pydantic Settings.
Reads all values from environment variables / .env file.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # App
    app_env: str = "development"
    debug: bool = True
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # LLM — Gemini (primary)
    gemini_api_key: str = ""

    # LLM — IBM Granite via HuggingFace Inference API (free)
    huggingface_api_key: str = ""
    granite_model: str = "ibm-granite/granite-3.3-8b-instruct"

    # External APIs
    openaq_api_key: str = ""
    imd_api_key: str = ""
    weatherapi_key: str = ""

    # Auth (JWT)
    jwt_secret_key: str = "change_this_to_a_random_secret_string_at_least_32_chars"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 10080  # 7 days

    # Language
    default_language: str = "auto"  # auto | en | hi

    # Database
    sqlite_db_path: str = "./climate_assistant.db"
    chroma_db_path: str = "./chroma_db"

    # RAG
    embedding_model: str = "all-MiniLM-L6-v2"
    top_k_results: int = 5
    max_context_length: int = 4000

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]

    @property
    def use_gemini(self) -> bool:
        return bool(self.gemini_api_key)

    @property
    def use_granite(self) -> bool:
        return bool(self.huggingface_api_key)


@lru_cache()
def get_settings() -> Settings:
    return Settings()
