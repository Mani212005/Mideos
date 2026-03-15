"""Generate Manim code per scene via Gemini and optional validation."""

from pathlib import Path
from typing import Callable, Optional

from mideos.core.script_parser import ParsedScript, Scene
from mideos.models.gemini_client import GeminiClient
from mideos.rendering.vertical_config import DEFAULT_VERTICAL_CONFIG, VerticalConfig
from mideos.utils.logger import get_logger

logger = get_logger(__name__)


class VisualGenerator:
    """Generate Manim code for each scene using Gemini."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        vertical_config: Optional[VerticalConfig] = None,
        validator: Optional[Callable[[str], tuple[bool, str]]] = None,
    ):
        self._client = GeminiClient(api_key=api_key)
        self._vertical = vertical_config or DEFAULT_VERTICAL_CONFIG
        self._validator = validator

    def generate_code_for_scene(
        self,
        scene: Scene,
        style_hint: Optional[str] = None,
        max_attempts: int = 3,
    ) -> str:
        """Return Manim Python code for one scene; retry on validation failure."""
        last_error = None
        for attempt in range(max_attempts):
            code = self._client.generate_manim_code(
                scene.text,
                scene_id=scene.scene_id,
                style_hint=style_hint,
            )
            if not self._validator:
                return code
            ok, err = self._validator(code)
            if ok:
                return code
            last_error = err
            logger.warning("Attempt %s validation failed: %s", attempt + 1, err)
        raise ValueError(f"Generated code invalid after {max_attempts} attempts: {last_error}")

    def generate_all(
        self,
        script: ParsedScript,
        output_dir: Path,
        style_hint: Optional[str] = None,
    ) -> list[tuple[Scene, Path]]:
        """
        Generate Manim code for each scene, write to output_dir, return
        list of (scene, path_to_py_file).
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        results: list[tuple[Scene, Path]] = []
        config_snippet = self._vertical.to_manim_config_snippet()

        for scene in script.scenes:
            code = self.generate_code_for_scene(scene, style_hint=style_hint)
            # Ensure config is in construct()
            if "config.pixel_width" not in code and "config.frame_width" not in code:
                code = code.replace("def construct(self):", "def construct(self):" + config_snippet)
            path = output_dir / f"scene_{scene.scene_id}.py"
            path.write_text(code, encoding="utf-8")
            results.append((scene, path))
            logger.info("Generated %s", path)
        return results
