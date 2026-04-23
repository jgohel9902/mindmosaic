"""Insights, patterns, and crisis resources."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import JournalEntry, User
from ..schemas import InsightsResponse
from ..services import crisis as crisis_svc
from ..services import insights as insights_svc

router = APIRouter(prefix="/api/insights", tags=["insights"])


@router.get("", response_model=InsightsResponse)
def get_insights(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    entries = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == user.id)
        .order_by(JournalEntry.created_at.asc())
        .all()
    )
    return insights_svc.build(entries)


@router.get("/crisis-resources")
def get_crisis_resources():
    """Public endpoint - always available, no auth required."""
    return {"resources": crisis_svc.CRISIS_RESOURCES}
