from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central application configuration loaded from environment variables."""

    app_name: str = Field(default="FOX Live Monitor")
    environment: str = Field(default="local")
    stt_provider: Literal["openai", "local", "mock"] = Field(default="openai")
    llm_provider: Literal["openai", "local", "mock"] = Field(default="openai")
    openai_api_key: str | None = Field(default=None)
    openai_whisper_model: str = Field(default="whisper-1")
    openai_chat_model: str = Field(default="gpt-4o-mini")
    ffmpeg_input_url: str = Field(
        default="https://www.livenowfox.com/live",
        description="Remote livestream URL to capture.",
    )
    chunk_dir: Path = Field(default=Path("./audio_chunks"))
    chunk_length_seconds: int = Field(default=60)
    chunk_format: str = Field(default="wav")
    database_url: str = Field(default="sqlite:///./monitor.db")
    log_level: str = Field(default="INFO")
    metrics_window: int = Field(default=20)
    retry_attempts: int = Field(default=3)
    retry_backoff_seconds: float = Field(default=3.0)
    websocket_buffer: int = Field(default=100)
    sample_rate: int = Field(default=16000)
    channels: int = Field(default=1)
    ffmpeg_binary: str = Field(default="ffmpeg")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

