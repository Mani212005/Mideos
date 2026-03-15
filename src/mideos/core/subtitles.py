"""Generate SRT/subtitles from script and optionally burn into video."""

from pathlib import Path
from typing import List, Optional

from mideos.core.script_parser import ParsedScript
from mideos.utils.logger import get_logger

logger = get_logger(__name__)

# ~2.5 words per second for timing
WORDS_PER_SECOND = 2.5


def _format_srt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def generate_srt(script: ParsedScript, output_path: Optional[Path] = None) -> str:
    """Generate SRT content from script scenes; optionally write to file."""
    lines: List[str] = []
    t = 0.0
    for i, scene in enumerate(script.scenes):
        duration = scene.estimated_duration
        end = t + duration
        lines.append(str(i + 1))
        lines.append(f"{_format_srt_time(t)} --> {_format_srt_time(end)}")
        lines.append(scene.text.strip())
        lines.append("")
        t = end
    srt = "\n".join(lines)
    if output_path:
        Path(output_path).write_text(srt, encoding="utf-8")
        logger.info("Wrote SRT: %s", output_path)
    return srt


def burn_subtitles_into_video(
    video_path: Path,
    srt_path: Path,
    output_path: Path,
) -> Path:
    """Burn SRT into video using ffmpeg (subtitles in lower third)."""
    import subprocess
    srt_path = Path(srt_path).resolve()
    video_path = Path(video_path).resolve()
    output_path = Path(output_path).resolve()
    # Escape for ffmpeg filter: escape ' and :
    srt_esc = str(srt_path).replace("\\", "/").replace(":", "\\:")
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-vf", f"subtitles=filename='{srt_esc}':force_style='FontSize=24,MarginV=80'",
        "-c:a", "copy",
        str(output_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return output_path
