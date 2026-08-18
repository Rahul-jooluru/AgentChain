"""Permission API routes (Phase 1 stubs)."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Permission
from app.schemas import PermissionOut

router = APIRouter(prefix="/permissions", tags=["permissions"])


@router.get("/{agent_id}", response_model=PermissionOut)
def get_agent_permissions(agent_id: UUID, db: Session = Depends(get_db)):
    permission = (
        db.query(Permission)
        .filter(Permission.agent_id == agent_id, Permission.is_active.is_(True))
        .first()
    )
    if not permission:
        raise HTTPException(status_code=404, detail="Permissions not found for agent")
    return permission
