"""Scene timing metadata for audio-visual sync."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from mideos.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class SceneTiming:
    """Per-scene start/end in seconds."""

    scene_id: int
    start: float
    end: float
    video_path: Optional[Path] = None


def get_audio_duration(audio_path: Path) -> float:
    """Return duration in seconds."""
    try:
        from moviepy.editor import AudioFileClip
        with AudioFileClip(str(audio_path)) as clip:
            return float(clip.duration)
    except Exception as e:
        logger.warning("Could not get audio duration: %s", e)
        return 0.0


def get_video_duration(video_path: Path) -> float:
    """Return duration in seconds."""
    try:
        from moviepy.editor import VideoFileClip
        with VideoFileClip(str(video_path)) as clip:
            return float(clip.duration)
    except Exception as e:
        logger.warning("Could not get video duration: %s", e)
        return 0.0


def build_timing_metadata(
    scene_video_paths: list[Path],
    voice_path: Path,
) -> list[SceneTiming]:
    """Build per-scene timing for sync reporting."""
    audio_duration = get_audio_duration(voice_path)
    timings: list[SceneTiming] = []
    t = 0.0
    for i, p in enumerate(scene_video_paths):
        dur = get_video_duration(p)
        timings.append(
            SceneTiming(
                scene_id=i + 1,
                start=t,
                end=t + dur,
                video_path=p,
            )
        )
        t += dur
    if timings and abs(t - audio_duration) > 0.5:
        logger.info(
            "Timing: total video %.1fs vs audio %.1fs",
            t,
            audio_duration,
        )
    return timings
