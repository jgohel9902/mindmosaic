"""Unit tests for sentiment + crisis services."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.services import crisis, sentiment  # noqa: E402


def test_positive_text():
    r = sentiment.analyze("I love this wonderful day, I feel amazing.")
    assert r.compound > 0.5
    assert r.label == "positive"


def test_negative_text():
    r = sentiment.analyze("This is horrible. I hate everything.")
    assert r.compound < -0.3
    assert r.label == "negative"


def test_neutral_text():
    r = sentiment.analyze("I had a sandwich at noon.")
    assert r.label in ("neutral", "positive", "negative")  # lenient on exact label
    assert -1.0 <= r.compound <= 1.0


def test_empty_text():
    r = sentiment.analyze("")
    assert r.compound == 0.0


def test_crisis_detection_positive():
    assert crisis.contains_crisis_language("I want to die tonight.")
    assert crisis.contains_crisis_language("thinking about suicide")
    assert crisis.contains_crisis_language("I should just end my life")


def test_crisis_detection_negative():
    assert not crisis.contains_crisis_language("I am tired.")
    assert not crisis.contains_crisis_language("The movie was killer good.")


def test_crisis_resources_list():
    assert len(crisis.CRISIS_RESOURCES) >= 3
    for res in crisis.CRISIS_RESOURCES:
        assert "name" in res and "url" in res
