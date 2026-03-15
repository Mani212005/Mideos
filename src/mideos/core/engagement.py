"""Short-form engagement checks (hook, safe zones, readability)."""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from mideos.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class EngagementReport:
    """Summary of engagement-oriented checks."""

    has_hook_in_first_3s: bool = False
    first_3s_text: Optional[str] = None
    total_duration: float = 0.0
    scene_count: int = 0
    warnings: List[str] = None

    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []


def _end_sec(t: dict) -> float:
    return t.get("end") if isinstance(t, dict) else getattr(t, "end", 0.0)


def check_hook_in_first_3s(
    script_scenes: List[dict],
    scene_timings: List,
) -> bool:
    """True if first 3 seconds contain meaningful content (first scene)."""
    if not script_scenes or not scene_timings:
        return False
    first_end = _end_sec(scene_timings[0])
    return first_end >= 3.0 or len(script_scenes[0].get("text", "")) > 20


def generate_engagement_report(
    script_scenes: List[dict],
    scene_timings: List,
    total_duration: float,
) -> EngagementReport:
    """Generate a simple engagement metrics report."""
    report = EngagementReport(
        total_duration=total_duration,
        scene_count=len(script_scenes),
    )
    report.has_hook_in_first_3s = check_hook_in_first_3s(script_scenes, scene_timings)
    if script_scenes:
        report.first_3s_text = script_scenes[0].get("text", "")[:80]
    if total_duration > 60:
        report.warnings.append("Video longer than 60s; consider shortening for short-form.")
    if report.scene_count == 0:
        report.warnings.append("No scenes.")
    return report
