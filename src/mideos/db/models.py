"""SQLAlchemy models for videos, scripts, generation history."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session

Base = declarative_base()


class VideoJob(Base):
    """Video generation job (metadata, status, file paths)."""

    __tablename__ = "videos"

    id = Column(String(36), primary_key=True)
    title = Column(String(512), nullable=True)
    description = Column(Text, nullable=True)
    status = Column(String(32), default="queued")  # queued, running, completed, failed
    output_path = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    style = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ScriptRecord(Base):
    """Stored script (original text, scene count) for reproducibility."""

    __tablename__ = "scripts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(String(36), nullable=False, index=True)
    raw_text = Column(Text, nullable=False)
    scene_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class GenerationHistory(Base):
    """Per-scene generation history (for reproducibility and debugging)."""

    __tablename__ = "generation_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(String(36), nullable=False, index=True)
    scene_id = Column(Integer, nullable=False)
    success = Column(Integer, default=1)  # 1 success, 0 fail
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


_engine = None
_SessionLocal: Optional[sessionmaker] = None


def get_engine():
    global _engine
    if _engine is None:
        import os
        url = os.environ.get("DATABASE_URL", "sqlite:///./mideos.db")
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        _engine = create_engine(url, echo=False)
    return _engine


def init_db():
    """Create tables if they do not exist."""
    engine = get_engine()
    Base.metadata.create_all(engine)
    return engine


def get_session() -> Session:
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())
    return _SessionLocal()
