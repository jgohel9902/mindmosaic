"""Sentiment analysis using VADER (free, offline, no API key)."""
from dataclasses import dataclass

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()


@dataclass
class SentimentResult:
    compound: float  # -1 (most negative) to 1 (most positive)
    positive: float
    negative: float
    neutral: float

    @property
    def label(self) -> str:
        if self.compound >= 0.05:
            return "positive"
        if self.compound <= -0.05:
            return "negative"
        return "neutral"


def analyze(text: str) -> SentimentResult:
    """Run VADER sentiment analysis on text."""
    if not text or not text.strip():
        return SentimentResult(0.0, 0.0, 0.0, 1.0)
    scores = _analyzer.polarity_scores(text)
    return SentimentResult(
        compound=scores["compound"],
        positive=scores["pos"],
        negative=scores["neg"],
        neutral=scores["neu"],
    )
