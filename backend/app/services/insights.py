"""Insights engine: streaks + daily mood trend."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from statistics import mean

from ..models import JournalEntry
from ..schemas import MoodTrendPoint


def compute_streak(entries: list[JournalEntry]) -> int:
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


def mood_trend(entries: list[JournalEntry], days: int = 30) -> list[MoodTrendPoint]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    buckets: dict[date, list[JournalEntry]] = defaultdict(list)
    for e in entries:
        if e.created_at >= cutoff:
            buckets[e.created_at.date()].append(e)
    points: list[MoodTrendPoint] = []
    for day, group in sorted(buckets.items()):
        points.append(MoodTrendPoint(
            date=day.isoformat(),
            avg_mood=round(mean(g.mood_score for g in group), 2),
            avg_sentiment=round(mean(g.sentiment_compound for g in group), 3),
            entry_count=len(group),
        ))
    return points
