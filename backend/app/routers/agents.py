"""Agent API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Agent
from app.schemas import AgentListOut, AgentOut

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("", response_model=AgentListOut)
def list_agents(db: Session = Depends(get_db)):
    agents = db.query(Agent).order_by(Agent.reputation_score.desc()).all()
    return AgentListOut(agents=agents, total=len(agents))


@router.get("/{agent_id}", response_model=AgentOut)
def get_agent(agent_id: UUID, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent
