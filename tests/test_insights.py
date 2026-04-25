"""Unit tests for insights engine (tag impact, streaks, trends)."""
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.models import JournalEntry  # noqa: E402
from app.services import insights  # noqa: E402


def _entry(mood: int, tags: str = "", days_ago: int = 0, sentiment_compound: float = 0.0):
    e = JournalEntry(
        user_id=1,
        content="x",
        mood_score=mood,
        tags=tags,
        sentiment_compound=sentiment_compound,
    )
    e.created_at = datetime.utcnow() - timedelta(days=days_ago)
    return e


def test_streak_counts_consecutive_days():
    entries = [_entry(5, days_ago=i) for i in range(5)]
    assert insights.compute_streak(entries) == 5


def test_streak_broken_by_gap():
    entries = [_entry(5, days_ago=0), _entry(5, days_ago=1), _entry(5, days_ago=3)]
    assert insights.compute_streak(entries) == 2


def test_streak_zero_for_empty():
    assert insights.compute_streak([]) == 0


def test_tag_impacts_identifies_positive_tag():
    entries = [
        _entry(9, "exercise", 0), _entry(9, "exercise", 1), _entry(9, "exercise", 2),
        _entry(4, "", 3), _entry(4, "", 4), _entry(4, "", 5),
    ]
    tags = insights.tag_impacts(entries)
    ex = next(t for t in tags if t.tag == "exercise")
    assert ex.impact == "positive"
    assert ex.occurrences == 3


def test_tag_impacts_ignores_rare_tags():
    entries = [_entry(5, "rare", 0), _entry(5, "common", 0), _entry(5, "common", 1)]
    tags = insights.tag_impacts(entries, min_occurrences=2)
    assert all(t.tag != "rare" for t in tags)


def test_mood_trend_buckets_by_day():
    entries = [
        _entry(5, "", 0), _entry(7, "", 0),  # today
        _entry(3, "", 1),                     # yesterday
    ]
    trend = insights.mood_trend(entries)
    assert len(trend) == 2
    today = trend[-1]
    assert today.entry_count == 2
    assert today.avg_mood == 6.0


def test_build_full_response_for_new_user():
    r = insights.build([])
    assert r.total_entries == 0
    assert r.current_streak_days == 0
    assert r.crisis_alert is False
    assert r.mood_trend == []


def test_build_surfaces_observations():
    entries = [_entry(9, "yoga", i) for i in range(10)]
    r = insights.build(entries)
    assert r.total_entries == 10
    assert len(r.observations) > 0
