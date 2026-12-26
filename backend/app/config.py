"""Application settings, read from environment variables or the .env file."""

import re
from pathlib import Path
from typing import Annotated

from pydantic import AfterValidator, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # Real environment variables win over .env, so Render and CI need no .env file.
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        extra="ignore",
        # Keeps secrets out of the error message when a value is invalid.
        hide_input_in_errors=True,
    )

    # Hosting companies write postgresql://, but SQLAlchemy also needs the name of the driver.
    database_url: Annotated[
        str, AfterValidator(lambda url: re.sub(r"^postgres(ql)?://", "postgresql+psycopg://", url))
    ]
    # Anyone who knows this can log in as anyone, so the app refuses to start with a weak one.
    jwt_secret: str = Field(min_length=32)
    # One working day. There is no refresh token, so people log in again after this.
    access_token_minutes: int = 480
    # Changing the model means re-running ingestion. It must produce 384 numbers per text. Both
    # repositories must contain the file named in app/rag/onnx_model.py.
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L6-v2"

    # How many processor cores each model may use. 0 means all of them.
    model_threads: int = 0

    groq_api_key: str = ""
    # The fast model classifies the request. The strong model writes and checks the answer.
    # Both must support strict structured outputs and reasoning_effort.
    groq_fast_model: str = "openai/gpt-oss-20b"
    groq_strong_model: str = "openai/gpt-oss-120b"
    groq_max_retries: int = 2

    # Protects the daily Groq quota, which all users share.
    chat_messages_per_day: int = 25


settings = Settings()
