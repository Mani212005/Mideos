"""Structured logging for the generation pipeline."""

import logging
import sys
from pathlib import Path
from typing import Optional


def get_logger(
    name: str = "mideos",
    level: Optional[str] = None,
    log_file: Optional[Path] = None,
) -> logging.Logger:
    """Create or return a logger with console and optional file handler."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    from mideos.utils.config import get_config
    cfg = get_config()
    log_level = level or cfg.log_level
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    if log_file is not None:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    else:
        cache_dir = cfg.cache_dir
        if cache_dir:
            cache_dir.mkdir(parents=True, exist_ok=True)
            fh = logging.FileHandler(cache_dir / "mideos.log", encoding="utf-8")
            fh.setFormatter(fmt)
            logger.addHandler(fh)

    return logger
