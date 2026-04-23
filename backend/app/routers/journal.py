"""Journal entry CRUD routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import JournalEntry, User
from ..schemas import JournalCreate, JournalOut
from ..services import crisis, sentiment

router = APIRouter(prefix="/api/journal", tags=["journal"])


@router.post("", response_model=JournalOut, status_code=status.HTTP_201_CREATED)
def create_entry(
    payload: JournalCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    s = sentiment.analyze(payload.content)
    entry = JournalEntry(
        user_id=user.id,
        content=payload.content,
        mood_score=payload.mood_score,
        tags=payload.tags,
        sentiment_compound=s.compound,
        sentiment_positive=s.positive,
        sentiment_negative=s.negative,
        sentiment_neutral=s.neutral,
        crisis_flag=int(crisis.contains_crisis_language(payload.content)),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("", response_model=list[JournalOut])
def list_entries(
    limit: int = 50,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    entries = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == user.id)
        .order_by(JournalEntry.created_at.desc())
        .limit(min(limit, 500))
        .all()
    )
    return entries


@router.get("/{entry_id}", response_model=JournalOut)
def get_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    entry = (
        db.query(JournalEntry)
        .filter(JournalEntry.id == entry_id, JournalEntry.user_id == user.id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found.")
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    entry = (
        db.query(JournalEntry)
        .filter(JournalEntry.id == entry_id, JournalEntry.user_id == user.id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found.")
    db.delete(entry)
    db.commit()
    return None
