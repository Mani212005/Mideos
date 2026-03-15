"""Batch video processing: queue and progress."""

import threading
import uuid
from pathlib import Path
from typing import Any, Callable, Optional

from mideos.utils.logger import get_logger

logger = get_logger(__name__)

_batch_jobs: dict[str, dict[str, Any]] = {}
_lock = threading.Lock()


def enqueue(
    script: str,
    title: Optional[str] = None,
    style: Optional[str] = None,
    callback: Optional[Callable[[str, Path], None]] = None,
) -> str:
    """Add a video job to the batch queue. Returns batch_job_id."""
    batch_id = str(uuid.uuid4())
    with _lock:
        _batch_jobs[batch_id] = {
            "status": "queued",
            "script": script,
            "title": title,
            "style": style,
            "progress": 0,
            "message": "",
            "output_path": None,
            "error": None,
            "callback": callback,
        }
    return batch_id


def get_batch_status(batch_id: str) -> Optional[dict]:
    with _lock:
        return _batch_jobs.get(batch_id, {}).copy()


def set_batch_running(batch_id: str, message: str = ""):
    with _lock:
        if batch_id in _batch_jobs:
            _batch_jobs[batch_id]["status"] = "running"
            _batch_jobs[batch_id]["message"] = message


def set_batch_progress(batch_id: str, progress: float, message: str = ""):
    with _lock:
        if batch_id in _batch_jobs:
            _batch_jobs[batch_id]["progress"] = progress
            _batch_jobs[batch_id]["message"] = message


def set_batch_completed(batch_id: str, output_path: Path):
    with _lock:
        if batch_id in _batch_jobs:
            _batch_jobs[batch_id]["status"] = "completed"
            _batch_jobs[batch_id]["output_path"] = str(output_path)
            _batch_jobs[batch_id]["progress"] = 1.0
    job = _batch_jobs.get(batch_id)
    if job and callable(job.get("callback")):
        try:
            job["callback"](batch_id, output_path)
        except Exception as e:
            logger.warning("Batch callback error: %s", e)


def set_batch_failed(batch_id: str, error: str):
    with _lock:
        if batch_id in _batch_jobs:
            _batch_jobs[batch_id]["status"] = "failed"
            _batch_jobs[batch_id]["error"] = error
