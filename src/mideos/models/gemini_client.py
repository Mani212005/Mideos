"""Gemini API client for generating Manim code."""

from typing import Optional

from mideos.utils.config import get_config
from mideos.utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are an expert at writing Manim (manimcommunity/manim) animation code for educational short-form vertical videos.
- Output ONLY valid Python code: a single class that inherits from manim.Scene, with a construct(self) method.
- Use 9:16 vertical format: set config.pixel_width=1080, config.pixel_height=1920, config.frame_width=9, config.frame_height=16 at the start of construct().
- Use manim imports: from manim import *
- Prefer clear, readable text and simple animations (Write, FadeIn, etc.).
- Keep total duration suitable for the given scene text (roughly 1-2 seconds per sentence).
- Do not use file I/O, network calls, or anything outside Manim scene logic.
- Return only the class definition and necessary imports, no markdown code fences."""

USER_PROMPT_TEMPLATE = """Generate a Manim Scene class for this narration (vertical 9:16):

"{scene_text}"

Class name must be a valid Python identifier (e.g. Scene1 or BackpropScene)."""


class GeminiClient:
    """Generate Manim code from scene text via Gemini."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        cfg = get_config()
        self._api_key = api_key or cfg.gemini_api_key
        self._model = model or cfg.gemini_model
        if not self._api_key:
            raise ValueError("GEMINI_API_KEY is required for visual generation")

    def generate_manim_code(
        self,
        scene_text: str,
        scene_id: int = 1,
        style_hint: Optional[str] = None,
    ) -> str:
        """Return raw Python string (Manim scene class) for the given scene text."""
        import google.generativeai as genai
        genai.configure(api_key=self._api_key)
        model = genai.GenerativeModel(
            self._model,
            system_instruction=SYSTEM_PROMPT,
        )
        user = USER_PROMPT_TEMPLATE.format(scene_text=scene_text)
        if style_hint:
            user += f"\nStyle: {style_hint}."
        response = model.generate_content(user)
        if not response or not response.text:
            raise RuntimeError("Gemini returned no text")
        code = response.text.strip()
        # Strip markdown code block if present
        if code.startswith("```"):
            lines = code.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            code = "\n".join(lines)
        return code
