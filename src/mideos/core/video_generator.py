"""Orchestrate full pipeline: script -> TTS -> visuals -> assembly."""

from pathlib import Path
from typing import Optional

from mideos.core.script_parser import ParsedScript, ScriptParser, parse_script
from mideos.core.tts_generator import TTSGenerator
from mideos.core.video_assembler import VideoAssembler
from mideos.core.visual_generator import VisualGenerator
from mideos.rendering.code_validator import validate_manim_code
from mideos.rendering.manim_executor import ManimExecutor
from mideos.utils.config import get_config
from mideos.utils.logger import get_logger

logger = get_logger(__name__)


class VideoGenerator:
    """Generate a short-form video from script and topic metadata."""

    def __init__(
        self,
        aspect_ratio: str = "9:16",
        resolution: tuple[int, int] = (1080, 1920),
        output_dir: Optional[Path] = None,
    ):
        self.aspect_ratio = aspect_ratio
        self.resolution = resolution
        cfg = get_config()
        self._output_dir = Path(output_dir or cfg.output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)
        self._script_parser = ScriptParser()
        self._tts = TTSGenerator()
        self._visual = VisualGenerator(validator=validate_manim_code)
        self._manim = ManimExecutor()
        self._assembler = VideoAssembler(
            width=resolution[0],
            height=resolution[1],
        )

    def create(
        self,
        script: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        duration: Optional[int] = None,
        style_hint: Optional[str] = None,
        skip_failed_scenes: bool = False,
    ) -> Path:
        """
        Run full pipeline: parse script -> TTS -> generate Manim per scene ->
        render -> assemble. Returns path to final video.
        If skip_failed_scenes=True, skip scenes that fail validation/render and continue.
        """
        parsed = parse_script(script)
        if not parsed.scenes:
            raise ValueError("Script produced no scenes")
        logger.info("Parsed %s scenes", len(parsed.scenes))

        voice_path = self._output_dir / "voice_track.wav"
        self._tts.generate(parsed, output_path=voice_path)

        code_dir = self._output_dir / "scenes_code"
        try:
            scene_code_paths = self._visual.generate_all(
                parsed,
                code_dir,
                style_hint=style_hint,
            )
        except ValueError as e:
            if not skip_failed_scenes:
                raise
            logger.warning("Visual generation failed, skipping: %s", e)
            scene_code_paths = []

        scene_videos: list[Path] = []
        for scene, py_path in scene_code_paths:
            try:
                vid = self._manim.render(py_path, output_dir=self._output_dir)
                scene_videos.append(vid)
            except Exception as e:
                logger.warning("Scene %s render failed: %s", scene.scene_id, e)
                if not skip_failed_scenes:
                    raise

        if not scene_videos:
            raise RuntimeError("No scenes rendered successfully")

        final = self._assembler.assemble(
            scene_videos,
            voice_path,
            output_path=self._output_dir / "final.mp4",
        )
        return final
