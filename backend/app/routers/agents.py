"""Agent API routes with registration and filtering."""

from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Agent, AgentCapability, Transaction
from app.schemas import AgentListOut, AgentOut, AgentCreate
from app.blockchain_service import blockchain

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("", response_model=AgentListOut)
def list_agents(
    search: Optional[str] = Query(None),
    capability: Optional[str] = Query(None),
    min_reputation: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Agent)
    if search:
        q = q.filter(Agent.name.ilike(f"%{search}%"))
    if capability:
        q = q.join(Agent.capabilities).filter(AgentCapability.capability.ilike(f"%{capability}%"))
    if min_reputation is not None:
        q = q.filter(Agent.reputation_score >= min_reputation)
    if max_price is not None:
        q = q.filter(Agent.price <= max_price)

    agents = q.order_by(Agent.reputation_score.desc()).all()
    return AgentListOut(agents=agents, total=len(agents))


@router.post("/register", response_model=AgentOut)
def register_agent(payload: AgentCreate, db: Session = Depends(get_db)):
    # validate unique wallet
    exists = db.query(Agent).filter(Agent.wallet_address == payload.wallet_address).first()
    if exists:
        raise HTTPException(status_code=400, detail="Wallet address already registered")
    if db.query(Agent).filter(Agent.name.ilike(payload.name)).first():
        raise HTTPException(status_code=400, detail="Agent name already registered")

    agent = Agent(
        name=payload.name,
        description=payload.description,
        wallet_address=payload.wallet_address,
        owner_address=payload.owner_address,
        price=payload.price,
        status="active",
    )
    db.add(agent)
    db.flush()

    # create capabilities
    for cap in payload.capabilities:
        ac = AgentCapability(agent_id=agent.id, capability=cap)
        db.add(ac)

    db.commit()

    # store metadata off-chain (for demo, metadata_uri is a simple local tag)
    metadata_uri = f"agent://{agent.id}"
    agent.metadata_uri = metadata_uri
    db.add(agent)
    db.commit()

    # register on-chain (simulated via BlockchainService)
    tx = blockchain.register_agent(agent.wallet_address, agent.owner_address, agent.name, metadata_uri)

    # store transaction record
    tx_rec = Transaction(
        task_id=None,
        from_address=agent.owner_address,
        to_address=agent.wallet_address,
        amount=0,
        tx_hash=tx.get("tx_hash"),
        tx_type="agent_registration",
        status=tx.get("status", "pending"),
    )
    db.add(tx_rec)

    agent.is_registered = True
    agent.registration_tx = tx.get("tx_hash")
    db.add(agent)
    db.commit()

    return agent


@router.post("/{agent_id}/deactivate", response_model=AgentOut)
def deactivate_agent(agent_id: UUID, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    agent.status = "deactivated"
    db.commit()
    db.refresh(agent)
    return agent



@router.get("/{agent_id}", response_model=AgentOut)
def get_agent(agent_id: UUID, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent
