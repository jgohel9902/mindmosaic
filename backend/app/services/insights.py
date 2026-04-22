"""
Insights engine: derives mood trends, tag impacts, observations, and streaks
from a user's journal entries. Pure-Python, no external dependencies.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from statistics import mean

from ..models import JournalEntry
from ..schemas import InsightsResponse, MoodTrendPoint, TagImpact


# ---------- helpers ----------
def _parse_tags(raw: str) -> list[str]:
    return [t.strip().lower() for t in raw.split(",") if t.strip()]


def _avg(values: list[float]) -> float | None:
    return round(mean(values), 2) if values else None


# ---------- public ----------
def compute_streak(entries: list[JournalEntry]) -> int:
    """Consecutive days with at least one entry, ending today or yesterday."""
    if not entries:
        return 0
    days = {e.created_at.date() for e in entries}
    today = date.today()
    # Allow streak to be intact even if user hasn't journaled yet today
    cursor = today if today in days else today - timedelta(days=1)
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def mood_trend(entries: list[JournalEntry], days: int = 30) -> list[MoodTrendPoint]:
    """Daily avg mood + sentiment for the last `days` days (oldest first)."""
    cutoff = datetime.utcnow() - timedelta(days=days)
    buckets: dict[date, list[JournalEntry]] = defaultdict(list)
    for e in entries:
        if e.created_at >= cutoff:
            buckets[e.created_at.date()].append(e)

    points: list[MoodTrendPoint] = []
    for day, group in sorted(buckets.items()):
        points.append(
            MoodTrendPoint(
                date=day.isoformat(),
                avg_mood=round(mean(g.mood_score for g in group), 2),
                avg_sentiment=round(mean(g.sentiment_compound for g in group), 3),
                entry_count=len(group),
            )
        )
    return points


def tag_impacts(entries: list[JournalEntry], min_occurrences: int = 2) -> list[TagImpact]:
    """Average mood by tag to surface what seems to help vs. hurt."""
    tag_moods: dict[str, list[int]] = defaultdict(list)
    for e in entries:
        for tag in _parse_tags(e.tags):
            tag_moods[tag].append(e.mood_score)

    overall_avg = mean(e.mood_score for e in entries) if entries else 5.0

    impacts: list[TagImpact] = []
    for tag, moods in tag_moods.items():
        if len(moods) < min_occurrences:
            continue
        tag_avg = mean(moods)
        if tag_avg >= overall_avg + 0.7:
            label = "positive"
        elif tag_avg <= overall_avg - 0.7:
            label = "negative"
        else:
            label = "neutral"
        impacts.append(
            TagImpact(
                tag=tag,
                avg_mood=round(tag_avg, 2),
                occurrences=len(moods),
                impact=label,
            )
        )
    # Rank by absolute deviation from overall avg (most impactful first)
    impacts.sort(key=lambda t: abs(t.avg_mood - overall_avg), reverse=True)
    return impacts


def observations(
    entries: list[JournalEntry],
    trend: list[MoodTrendPoint],
    tags: list[TagImpact],
) -> list[str]:
    """Plain-language, non-prescriptive observations."""
    obs: list[str] = []

    if len(entries) < 3:
        obs.append("Keep journaling — patterns become visible after a few entries.")
        return obs

    # Trend direction
    if len(trend) >= 4:
        first_half = trend[: len(trend) // 2]
        second_half = trend[len(trend) // 2 :]
        first_avg = mean(p.avg_mood for p in first_half)
        second_avg = mean(p.avg_mood for p in second_half)
        delta = second_avg - first_avg
        if delta >= 0.8:
            obs.append(f"Your mood has trended up by {delta:.1f} points recently.")
        elif delta <= -0.8:
            obs.append(f"Your mood has dipped by {abs(delta):.1f} points recently.")
        else:
            obs.append("Your mood has been relatively stable.")

    # Tags
    top_positive = next((t for t in tags if t.impact == "positive"), None)
    top_negative = next((t for t in tags if t.impact == "negative"), None)
    if top_positive:
        obs.append(
            f"Entries tagged '{top_positive.tag}' average {top_positive.avg_mood}/10 "
            f"across {top_positive.occurrences} days — above your baseline."
        )
    if top_negative:
        obs.append(
            f"Entries tagged '{top_negative.tag}' average {top_negative.avg_mood}/10 "
            f"across {top_negative.occurrences} days — worth a closer look."
        )

    # Consistency
    if len(trend) >= 7:
        obs.append(f"You've journaled on {len(trend)} distinct days this month.")

    return obs


def build(entries: list[JournalEntry]) -> InsightsResponse:
    """Top-level entry point used by the insights router."""
    now = datetime.utcnow()
    last_7 = [e for e in entries if e.created_at >= now - timedelta(days=7)]
    last_30 = [e for e in entries if e.created_at >= now - timedelta(days=30)]

    trend = mood_trend(entries, days=30)
    tags = tag_impacts(entries)
    obs = observations(entries, trend, tags)
    crisis = any(e.crisis_flag for e in last_7)

    return InsightsResponse(
        total_entries=len(entries),
        current_streak_days=compute_streak(entries),
        avg_mood_last_7=_avg([e.mood_score for e in last_7]),
        avg_mood_last_30=_avg([e.mood_score for e in last_30]),
        mood_trend=trend,
        tag_impacts=tags,
        observations=obs,
        crisis_alert=crisis,
    )
