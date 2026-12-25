"""Application settings, read from environment variables or the .env file."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # Real environment variables win over .env, so Render and CI need no .env file.
    model_config = SettingsConfigDict(env_file=REPO_ROOT / ".env", extra="ignore")

    database_url: str
    # Changing the model means re-running ingestion. It must produce 384 numbers per text.
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L6-v2"

    groq_api_key: str = ""
    # The fast model classifies the request. The strong model writes and checks the answer.
    # Both must support strict structured outputs and reasoning_effort.
    groq_fast_model: str = "openai/gpt-oss-20b"
    groq_strong_model: str = "openai/gpt-oss-120b"
    groq_max_retries: int = 2


settings = Settings()
