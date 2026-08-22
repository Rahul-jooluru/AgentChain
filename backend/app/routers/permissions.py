"""Permission API routes (Phase 1 stubs)."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Agent, Permission
from app.schemas import PermissionOut, PermissionUpdate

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


@router.put("/{agent_id}", response_model=PermissionOut)
def update_agent_permissions(agent_id: UUID, payload: PermissionUpdate, db: Session = Depends(get_db)):
    if payload.transaction_limit > payload.spending_limit:
        raise HTTPException(status_code=422, detail="Transaction limit cannot exceed daily spending limit")
    if not db.query(Agent).filter(Agent.id == agent_id).first():
        raise HTTPException(status_code=404, detail="Agent not found")
    permission = db.query(Permission).filter(Permission.agent_id == agent_id).first()
    if not permission:
        permission = Permission(agent_id=agent_id)
        db.add(permission)
    permission.spending_limit = payload.spending_limit
    permission.transaction_limit = payload.transaction_limit
    permission.allowed_actions = payload.allowed_actions
    permission.is_active = True
    db.commit()
    db.refresh(permission)
    return permission
