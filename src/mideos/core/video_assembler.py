"""Assemble scene videos and voice track into final MP4."""

from pathlib import Path
from typing import List, Optional

from mideos.utils.config import get_config
from mideos.utils.logger import get_logger

logger = get_logger(__name__)


class VideoAssembler:
    """Concatenate scene videos, sync with audio, export final MP4."""

    def __init__(
        self,
        width: Optional[int] = None,
        height: Optional[int] = None,
        fps: Optional[int] = None,
    ):
        cfg = get_config()
        self._width = width or cfg.video.width
        self._height = height or cfg.video.height
        self._fps = fps or cfg.video.fps

    def assemble(
        self,
        scene_video_paths: List[Path],
        voice_audio_path: Path,
        output_path: Optional[Path] = None,
        subtitle_srt_path: Optional[Path] = None,
        background_music_path: Optional[Path] = None,
        music_volume: float = 0.2,
    ) -> Path:
        """
        Concatenate scene videos, attach voice track, optionally mix background music.
        Returns path to output file. For burning subtitles, use subtitles.burn_subtitles_into_video after.
        """
        try:
            from moviepy.editor import (
                AudioFileClip,
                VideoFileClip,
                concatenate_videoclips,
                CompositeAudioClip,
            )
        except ImportError:
            raise ImportError("Install moviepy: pip install moviepy")

        cfg = get_config()
        out = output_path or (cfg.output_dir / "final.mp4")
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)

        if not scene_video_paths:
            raise ValueError("No scene videos to assemble")
        if not Path(voice_audio_path).exists():
            raise FileNotFoundError(voice_audio_path)

        clips = []
        for p in scene_video_paths:
            p = Path(p)
            if not p.exists():
                raise FileNotFoundError(p)
            clip = VideoFileClip(str(p))
            clips.append(clip)

        video = concatenate_videoclips(clips, method="compose")
        audio = AudioFileClip(str(voice_audio_path))

        # Optional: mix background music under voice
        if background_music_path and Path(background_music_path).exists():
            music = AudioFileClip(str(background_music_path))
            music = music.subclip(0, min(music.duration, audio.duration))
            music = music.volumex(music_volume)
            audio = audio.volumex(1.0)
            audio = CompositeAudioClip([audio, music])
            music.close()

        # Sync: match duration (trim video to audio or trim audio to video)
        duration = min(video.duration, audio.duration)
        video = video.subclip(0, duration)
        audio = audio.subclip(0, duration)
        video = video.set_audio(audio)
        video.write_videofile(
            str(out),
            codec=cfg.video.codec,
            audio_codec=cfg.video.audio_codec,
            fps=self._fps,
            preset="medium",
            logger=None,
        )
        video.close()
        audio.close()
        for c in clips:
            c.close()

        # Optional: burn subtitles with ffmpeg
        if subtitle_srt_path and Path(subtitle_srt_path).exists():
            from mideos.core.subtitles import burn_subtitles_into_video
            out_burn = out.parent / (out.stem + "_subtitled.mp4")
            burn_subtitles_into_video(out, Path(subtitle_srt_path), out_burn)
            out = out_burn

        logger.info("Final video: %s", out)
        return out
