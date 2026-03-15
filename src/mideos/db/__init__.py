"""Database layer (optional PostgreSQL)."""

from mideos.db.models import Base, VideoJob, ScriptRecord, GenerationHistory, init_db, get_session
from mideos.db.repository import save_video_job, get_video_job, save_script, list_video_jobs

__all__ = [
    "Base",
    "VideoJob",
    "ScriptRecord",
    "GenerationHistory",
    "init_db",
    "get_session",
    "save_video_job",
    "get_video_job",
    "save_script",
    "list_video_jobs",
]
