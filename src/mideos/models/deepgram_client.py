"""Deepgram TTS API client."""

from pathlib import Path
from typing import Any, Optional

from mideos.utils.config import get_config
from mideos.utils.logger import get_logger

logger = get_logger(__name__)


class DeepgramClient:
    """Generate speech from text via Deepgram API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        cfg = get_config()
        self._api_key = api_key or cfg.deepgram_api_key
        self._model = model or cfg.deepgram_model
        if not self._api_key:
            raise ValueError("DEEPGRAM_API_KEY is required for TTS")

    def synthesize(
        self,
        text: str,
        output_path: Path,
        *,
        word_timestamps: bool = True,
    ) -> tuple[Path, Optional[list[dict[str, Any]]]]:
        """
        Generate audio from text, save to output_path.
        Returns (path_to_audio, word_timestamps or None).
        """
        try:
            from deepgram import DeepgramClient as DG, SpeakOptions
        except ImportError:
            raise ImportError("Install deepgram-sdk: pip install deepgram-sdk")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        path_str = str(output_path)

        client = DG(self._api_key)
        options = SpeakOptions(
            model=self._model,
            encoding="linear16",
            sample_rate=24000,
            container="wav",
        )
        client.speak.rest.v("1").save(path_str, {"text": text}, options)

        timestamps: Optional[list[dict[str, Any]]] = None
        logger.info("TTS saved to %s", output_path)
        return output_path, timestamps
