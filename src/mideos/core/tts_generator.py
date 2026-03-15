"""TTS generation with caching and error handling."""

import hashlib
from pathlib import Path
from typing import Optional

from mideos.core.script_parser import ParsedScript
from mideos.models.deepgram_client import DeepgramClient
from mideos.utils.config import get_config
from mideos.utils.logger import get_logger

logger = get_logger(__name__)


class TTSGenerator:
    """Generate voice track from script; cache by text hash."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        cache_dir: Optional[Path] = None,
    ):
        cfg = get_config()
        self._client = DeepgramClient(api_key=api_key)
        self._cache_dir = Path(cache_dir or cfg.cache_dir) / "tts"
        self._cache_dir.mkdir(parents=True, exist_ok=True)

    def _cache_key(self, text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()[:16]

    def _cached_path(self, text: str) -> Optional[Path]:
        key = self._cache_key(text)
        path = self._cache_dir / f"{key}.wav"
        return path if path.exists() else None

    def generate(
        self,
        script: ParsedScript,
        output_path: Optional[Path] = None,
        use_cache: bool = True,
    ) -> Path:
        """
        Generate single voice file for full script text.
        Returns path to voice_track.wav.
        """
        full_text = script.raw_text or " ".join(s.text for s in script.scenes)
        if not full_text.strip():
            raise ValueError("Script has no text for TTS")

        if use_cache:
            cached = self._cached_path(full_text)
            if cached:
                logger.info("Using cached TTS: %s", cached)
                if output_path:
                    import shutil
                    output_path = Path(output_path)
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(cached, output_path)
                    return output_path
                return cached

        cfg = get_config()
        out = output_path or (cfg.output_dir / "voice_track.wav")
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)

        for attempt in range(3):
            try:
                path, _ = self._client.synthesize(full_text, out)
                if use_cache:
                    cache_path = self._cache_dir / f"{self._cache_key(full_text)}.wav"
                    import shutil
                    shutil.copy(path, cache_path)
                return path
            except Exception as e:
                logger.warning("TTS attempt %s failed: %s", attempt + 1, e)
                if attempt == 2:
                    raise
        raise RuntimeError("TTS failed after retries")
