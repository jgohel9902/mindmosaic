"""Insights engine: streak computation."""
from __future__ import annotations

from datetime import date, timedelta

from ..models import JournalEntry


def compute_streak(entries: list[JournalEntry]) -> int:
    """Consecutive days with at least one entry, ending today or yesterday."""
    if not entries:
        return 0
    days = {e.created_at.date() for e in entries}
    today = date.today()
    cursor = today if today in days else today - timedelta(days=1)
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak
