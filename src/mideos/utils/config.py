"""Environment and video configuration."""

import os
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_output_dir() -> Path:
    return Path.cwd() / "output"


def _default_cache_dir() -> Path:
    return Path.cwd() / ".mideos_cache"


class VideoSettings(BaseSettings):
    """Default video format settings (9:16 short-form)."""

    aspect_ratio: str = "9:16"
    width: int = 1080
    height: int = 1920
    fps: int = 60
    codec: str = "libx264"
    audio_codec: str = "aac"
    audio_bitrate: str = "128k"


class Settings(BaseSettings):
    """Application settings from environment and defaults."""

    model_config = SettingsConfigDict(
        env_prefix="MIDEOS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # API keys (no prefix for common names)
    gemini_api_key: Optional[str] = Field(default=None, validation_alias="GEMINI_API_KEY")
    deepgram_api_key: Optional[str] = Field(
        default=None, validation_alias="DEEPGRAM_API_KEY"
    )

    # Paths
    output_dir: Path = Field(default_factory=_default_output_dir)
    cache_dir: Path = Field(default_factory=_default_cache_dir)

    # Video defaults
    video: VideoSettings = Field(default_factory=VideoSettings)

    # Optional
    gemini_model: str = "gemini-2.0-flash-exp"
    deepgram_model: str = "aura-asteria-en"
    log_level: str = "INFO"


_settings: Optional[Settings] = None


def get_config() -> Settings:
    """Return singleton settings; load from env on first access."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
