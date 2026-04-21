"""Pydantic schemas for request / response validation."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------- User ----------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(default="", max_length=100)


class UserOut(BaseModel):
    id: int
    email: EmailStr
    display_name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ---------- Journal ----------
class JournalCreate(BaseModel):
    content: str = Field(min_length=1, max_length=10000)
    mood_score: int = Field(ge=1, le=10)
    tags: str = Field(default="", max_length=500)


class JournalOut(BaseModel):
    id: int
    content: str
    mood_score: int
    tags: str
    sentiment_compound: float
    sentiment_positive: float
    sentiment_negative: float
    sentiment_neutral: float
    crisis_flag: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- Insights ----------
class MoodTrendPoint(BaseModel):
    date: str
    avg_mood: float
    avg_sentiment: float
    entry_count: int


class TagImpact(BaseModel):
    tag: str
    avg_mood: float
    occurrences: int
    impact: str  # "positive" | "negative" | "neutral"


class InsightsResponse(BaseModel):
    total_entries: int
    current_streak_days: int
    avg_mood_last_7: float | None
    avg_mood_last_30: float | None
    mood_trend: list[MoodTrendPoint]
    tag_impacts: list[TagImpact]
    observations: list[str]
    crisis_alert: bool
