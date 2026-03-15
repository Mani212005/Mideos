"""Repository: persist and load video jobs and scripts."""

from typing import List, Optional

from mideos.db.models import VideoJob, ScriptRecord, get_session, init_db


def ensure_db():
    init_db()


def save_video_job(
    job_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: str = "queued",
    output_path: Optional[str] = None,
    error: Optional[str] = None,
    style: Optional[str] = None,
):
    session = get_session()
    try:
        job = session.query(VideoJob).filter(VideoJob.id == job_id).first()
        if not job:
            job = VideoJob(id=job_id)
            session.add(job)
        job.title = title
        job.description = description
        job.status = status
        job.output_path = output_path
        job.error = error
        job.style = style
        session.commit()
    finally:
        session.close()


def get_video_job(job_id: str) -> Optional[dict]:
    session = get_session()
    try:
        job = session.query(VideoJob).filter(VideoJob.id == job_id).first()
        if not job:
            return None
        return {
            "id": job.id,
            "title": job.title,
            "description": job.description,
            "status": job.status,
            "output_path": job.output_path,
            "error": job.error,
            "style": job.style,
            "created_at": job.created_at.isoformat() if job.created_at else None,
        }
    finally:
        session.close()


def save_script(video_id: str, raw_text: str, scene_count: int):
    session = get_session()
    try:
        rec = ScriptRecord(video_id=video_id, raw_text=raw_text, scene_count=scene_count)
        session.add(rec)
        session.commit()
    finally:
        session.close()


def list_video_jobs(limit: int = 50) -> List[dict]:
    session = get_session()
    try:
        jobs = session.query(VideoJob).order_by(VideoJob.created_at.desc()).limit(limit).all()
        return [
            {
                "id": j.id,
                "title": j.title,
                "status": j.status,
                "created_at": j.created_at.isoformat() if j.created_at else None,
            }
            for j in jobs
        ]
    finally:
        session.close()
