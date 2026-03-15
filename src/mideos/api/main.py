"""FastAPI app: create video, status, regenerate scene, download."""

import uuid
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Mideos API", version="0.1.0")

# Serve dashboard HTML
_templates_dir = Path(__file__).resolve().parent / "templates"


@app.get("/", response_class=HTMLResponse)
def dashboard():
    html = (_templates_dir / "dashboard.html").read_text(encoding="utf-8")
    return HTMLResponse(html)

# Job store: in-memory or DB when DATABASE_URL is set
_jobs: dict[str, dict] = {}


def _get_job(job_id: str) -> Optional[dict]:
    import os
    if os.environ.get("DATABASE_URL"):
        try:
            from mideos.db.repository import get_video_job
            return get_video_job(job_id)
        except Exception:
            pass
    return _jobs.get(job_id)


def _set_job(job_id: str, **kwargs):
    _jobs[job_id] = _jobs.get(job_id, {}) | kwargs
    import os
    if os.environ.get("DATABASE_URL"):
        try:
            from mideos.db.repository import save_video_job
            save_video_job(
                job_id,
                title=kwargs.get("title"),
                description=kwargs.get("description"),
                status=kwargs.get("status"),
                output_path=kwargs.get("output_path"),
                error=kwargs.get("error"),
                style=kwargs.get("style"),
            )
        except Exception:
            pass


class CreateVideoRequest(BaseModel):
    script: str = Field(..., description="Narration script")
    title: Optional[str] = None
    description: Optional[str] = None
    style: Optional[str] = None


class CreateVideoResponse(BaseModel):
    id: str
    status: str = "queued"
    message: str = "Video creation started"


def _run_generation(job_id: str, script: str, title: Optional[str], description: Optional[str], style: Optional[str]) -> None:
    try:
        from mideos.core.video_generator import VideoGenerator
        _set_job(job_id, status="running")
        out_dir = Path(__file__).resolve().parent.parent.parent.parent / "output" / job_id
        out_dir.mkdir(parents=True, exist_ok=True)
        gen = VideoGenerator(aspect_ratio="9:16", resolution=(1080, 1920), output_dir=out_dir)
        path = gen.create(
            script=script,
            title=title,
            description=description,
            style_hint=style,
            skip_failed_scenes=True,
        )
        _set_job(job_id, status="completed", output_path=str(path))
    except Exception as e:
        _set_job(job_id, status="failed", error=str(e))


@app.post("/api/v1/videos", response_model=CreateVideoResponse)
def create_video(req: CreateVideoRequest, background_tasks: BackgroundTasks):
    """Start video generation. Returns job id."""
    job_id = str(uuid.uuid4())
    _set_job(job_id, status="queued", script=req.script, title=req.title, description=req.description, style=req.style)
    background_tasks.add_task(
        _run_generation,
        job_id,
        req.script,
        req.title,
        req.description,
        req.style,
    )
    return CreateVideoResponse(id=job_id, status="queued", message="Video creation started")


@app.get("/api/v1/videos/{video_id}")
def get_video_status(video_id: str):
    """Return status and metadata for a video job."""
    j = _jobs.get(video_id) or _get_job(video_id)
    if j is None:
        raise HTTPException(status_code=404, detail="Video not found")
    j = j.copy() if isinstance(j, dict) else j
    return {
        "id": video_id,
        "status": j.get("status"),
        "output_path": j.get("output_path"),
        "error": j.get("error"),
    }


@app.post("/api/v1/videos/{video_id}/regenerate")
def regenerate_scene(video_id: str, scene_id: int):
    """Regenerate a specific scene (placeholder: returns 501)."""
    if _get_job(video_id) is None and video_id not in _jobs:
        raise HTTPException(status_code=404, detail="Video not found")
    raise HTTPException(status_code=501, detail="Scene regeneration not yet implemented")


@app.get("/api/v1/videos/{video_id}/download")
def download_video(video_id: str):
    """Download the final video file."""
    j = _jobs.get(video_id) or _get_job(video_id)
    if j is None:
        raise HTTPException(status_code=404, detail="Video not found")
    if j.get("status") != "completed":
        raise HTTPException(status_code=400, detail=f"Video not ready: {j.get('status')}")
    path = j.get("output_path")
    if not path or not Path(path).exists():
        raise HTTPException(status_code=404, detail="Output file not found")
    return FileResponse(path, filename="video.mp4", media_type="video/mp4")


# ----- Batch -----
@app.post("/api/v1/batch")
def batch_create(req: CreateVideoRequest):
    """Queue a video for batch processing; returns batch_id for status polling."""
    from mideos.api.batch import enqueue
    batch_id = enqueue(script=req.script, title=req.title, style=req.style)
    return {"batch_id": batch_id, "status": "queued"}


@app.get("/api/v1/batch/{batch_id}")
def batch_status(batch_id: str):
    """Get batch job status and progress."""
    from mideos.api.batch import get_batch_status
    s = get_batch_status(batch_id)
    if not s:
        raise HTTPException(status_code=404, detail="Batch not found")
    return s
