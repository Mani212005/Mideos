"""Manim configuration for 9:16 vertical short-form format."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class VerticalConfig:
    """Default settings for 1080x1920 (9:16) vertical video."""

    pixel_width: int = 1080
    pixel_height: int = 1920
    frame_width: float = 9.0
    frame_height: float = 16.0
    fps: int = 60
    background_color: str = "#000000"

    def to_manim_config_snippet(self) -> str:
        """Return Python snippet to set config in Manim scene."""
        return f"""
config.pixel_width = {self.pixel_width}
config.pixel_height = {self.pixel_height}
config.frame_width = {self.frame_width}
config.frame_height = {self.frame_height}
config.frame_rate = {self.fps}
config.background_color = "{self.background_color}"
"""

    def to_cli_args(self) -> list[str]:
        """CLI args for manim render (if supported)."""
        return [
            "-pq",  # quality + pixel
            "--resolution", f"{self.pixel_width},{self.pixel_height}",
            "--fps", str(self.fps),
        ]


# Default instance
DEFAULT_VERTICAL_CONFIG = VerticalConfig()
