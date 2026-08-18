"""Reputation API routes (Phase 1 stubs)."""

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ReputationEvent
from app.schemas import ReputationEventOut

router = APIRouter(prefix="/reputation", tags=["reputation"])


@router.get("/{agent_id}", response_model=list[ReputationEventOut])
def get_agent_reputation(agent_id: UUID, db: Session = Depends(get_db)):
    return (
        db.query(ReputationEvent)
        .filter(ReputationEvent.agent_id == agent_id)
        .order_by(ReputationEvent.created_at.desc())
        .limit(50)
        .all()
    )
