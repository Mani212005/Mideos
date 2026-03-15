"""Parse and segment narration scripts into scenes."""

import re
from typing import Any

from pydantic import BaseModel, Field


# ~150 words per minute → ~2.5 words per second; 1 word ≈ 0.4 s
WORDS_PER_SECOND = 2.5


class Scene(BaseModel):
    """Single scene with text and estimated duration."""

    scene_id: int
    text: str
    estimated_duration: float = Field(description="Estimated duration in seconds")


class ParsedScript(BaseModel):
    """Structured script with scenes."""

    scenes: list[Scene] = Field(default_factory=list)
    raw_text: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenes": [s.model_dump() for s in self.scenes],
            "raw_text": self.raw_text,
        }


class ScriptParser:
    """Parse script text into scenes (by sentence or paragraph)."""

    def __init__(
        self,
        scene_break: str = "---",
        segment_by: str = "sentence",
    ):
        self.scene_break = scene_break
        self.segment_by = segment_by  # "sentence" | "paragraph"

    def _estimate_duration(self, text: str) -> float:
        word_count = len(text.split())
        return max(1.0, word_count / WORDS_PER_SECOND)

    def _split_by_breaks(self, text: str) -> list[str]:
        if not text.strip():
            return []
        parts = re.split(r"\s*" + re.escape(self.scene_break) + r"\s*", text)
        return [p.strip() for p in parts if p.strip()]

    def _split_sentences(self, block: str) -> list[str]:
        # Simple sentence split on . ! ?
        return [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+", block)
            if s.strip()
        ]

    def _split_paragraphs(self, block: str) -> list[str]:
        return [p.strip() for p in block.split("\n\n") if p.strip()]

    def parse(self, script_text: str) -> ParsedScript:
        """Parse script into scenes; respect manual scene breaks first."""
        script_text = script_text.strip()
        if not script_text:
            return ParsedScript(raw_text=script_text)

        raw_blocks = self._split_by_breaks(script_text)
        scenes: list[Scene] = []
        scene_id = 1

        for block in raw_blocks:
            if self.segment_by == "paragraph":
                segments = self._split_paragraphs(block)
            else:
                segments = self._split_sentences(block)

            if not segments:
                seg = block
                segments = [seg] if seg else []

            for text in segments:
                if not text:
                    continue
                duration = self._estimate_duration(text)
                scenes.append(
                    Scene(scene_id=scene_id, text=text, estimated_duration=duration)
                )
                scene_id += 1

        return ParsedScript(scenes=scenes, raw_text=script_text)


def parse_script(script_text: str, **kwargs: Any) -> ParsedScript:
    """Convenience: parse script with default parser."""
    return ScriptParser(**kwargs).parse(script_text)
