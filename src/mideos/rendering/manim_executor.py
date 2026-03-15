"""Execute Manim scripts and capture rendered video paths."""

import re
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

from mideos.rendering.vertical_config import VerticalConfig
from mideos.utils.config import get_config
from mideos.utils.logger import get_logger

logger = get_logger(__name__)


class ManimExecutor:
    """Run Manim on a generated scene script and return path to rendered video."""

    def __init__(
        self,
        vertical_config: Optional[VerticalConfig] = None,
        quality: str = "l",  # l = 720p-ish, h = 1080p, p = production
    ):
        from mideos.rendering.vertical_config import DEFAULT_VERTICAL_CONFIG
        self._config = vertical_config or DEFAULT_VERTICAL_CONFIG
        self._quality = quality

    def _find_scene_class(self, code: str) -> Optional[str]:
        """Extract first Scene subclass name from code."""
        match = re.search(r"class\s+(\w+)\s*\(\s*Scene\s*\)", code)
        return match.group(1) if match else None

    def render(
        self,
        script_path: Path,
        output_dir: Optional[Path] = None,
        media_dir: Optional[Path] = None,
    ) -> Path:
        """
        Render the Manim script at script_path.
        Returns path to the rendered video file.
        """
        script_path = Path(script_path)
        if not script_path.exists():
            raise FileNotFoundError(script_path)
        code = script_path.read_text(encoding="utf-8")
        scene_class = self._find_scene_class(code)
        if not scene_class:
            raise ValueError(f"No Scene subclass found in {script_path}")

        cfg = get_config()
        out = output_dir or cfg.output_dir
        media = media_dir or cfg.cache_dir / "media"
        out.mkdir(parents=True, exist_ok=True)
        media.mkdir(parents=True, exist_ok=True)

        # Manim CLI: manim -pql file.py ClassName
        # -p: preview, -q: quality (l/m/h), -l: low quality
        # For 1080x1920 we use -qh and pass custom resolution if supported
        cmd = [
            sys.executable,
            "-m",
            "manim",
            "-qh",  # high quality, 1080p
            "--media_dir", str(media),
            str(script_path),
            scene_class,
        ]
        logger.info("Running: %s", " ".join(cmd))
        result = subprocess.run(
            cmd,
            cwd=str(script_path.parent),
            capture_output=True,
            text=True,
            timeout=300,
        )
        if result.returncode != 0:
            logger.error("Manim stderr: %s", result.stderr)
            raise RuntimeError(f"Manim render failed: {result.stderr or result.stdout}")

        # Find output video: media/videos/script_name/quality/ClassName.mp4
        script_name = script_path.stem
        video_dir = media / "videos" / script_name
        if not video_dir.exists():
            raise FileNotFoundError(f"Manim did not create video dir: {video_dir}")
        mp4s = list(video_dir.rglob("*.mp4"))
        if not mp4s:
            raise FileNotFoundError(f"No MP4 in {video_dir}")
        # Prefer 1080p folder (e.g. 1080p60 or 1920x1080)
        mp4s.sort(key=lambda p: (len(str(p)), str(p)))
        return mp4s[-1]
