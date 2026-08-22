"""Tasks router: create tasks, fund escrow, complete tasks, list tasks."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from app.database import get_db
from app.models import Task, Agent, Permission, TaskEvent, Transaction, ReputationEvent
from app.schemas import TaskOut, TaskCreate, TaskEventOut
from app.blockchain_service import blockchain

router = APIRouter(prefix="/tasks", tags=["tasks"])


def record_event(db: Session, task_id, event_type: str, payload: dict | None = None):
    ev = TaskEvent(task_id=task_id, event_type=event_type, payload=payload or {})
    db.add(ev)


@router.get("", response_model=list[TaskOut])
def list_tasks(agent_id: UUID | None = None, db: Session = Depends(get_db)):
    query = db.query(Task)
    if agent_id:
        query = query.filter((Task.requester_agent == agent_id) | (Task.provider_agent == agent_id))
    return query.order_by(Task.created_at.desc()).limit(50).all()


@router.get("/{task_id}/events", response_model=list[TaskEventOut])
def list_task_events(task_id: UUID, db: Session = Depends(get_db)):
    if not db.query(Task.id).filter(Task.id == task_id).first():
        raise HTTPException(status_code=404, detail="Task not found")
    return db.query(TaskEvent).filter(TaskEvent.task_id == task_id).order_by(TaskEvent.created_at.asc()).all()


@router.post("", response_model=TaskOut)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    # Validate requester and provider
    requester = db.query(Agent).filter(Agent.id == payload.requester_agent).first()
    provider = db.query(Agent).filter(Agent.id == payload.provider_agent).first()
    if not requester or not provider:
        raise HTTPException(status_code=404, detail="Requester or provider agent not found")
    if not provider.is_registered or provider.status != "active":
        raise HTTPException(status_code=400, detail="Provider is not available or not registered on-chain")

    if not requester.is_registered or requester.status != "active":
        raise HTTPException(status_code=400, detail="Requester is not available or not registered on-chain")

    # Permission check (deterministic): find requester permission record
    perm = db.query(Permission).filter(Permission.agent_id == requester.id).first()
    if perm:
        if Decimal(payload.amount) > perm.transaction_limit:
            raise HTTPException(status_code=400, detail="Amount exceeds agent transaction limit")
        if Decimal(payload.amount) > perm.spending_limit:
            raise HTTPException(status_code=400, detail="Amount exceeds agent spending limit")
        spent_total = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(Transaction.from_address == requester.wallet_address, Transaction.tx_type == "escrow_deposit").scalar()
        if Decimal(str(spent_total)) + Decimal(payload.amount) > perm.spending_limit:
            raise HTTPException(status_code=400, detail="Amount exceeds agent remaining daily spending limit")
        if "hire_agent" not in perm.allowed_actions:
            raise HTTPException(status_code=403, detail="Agent is not permitted to hire another agent")
        if payload.required_capability and payload.required_capability not in [cap.capability for cap in provider.capabilities]:
            raise HTTPException(status_code=403, detail="Capability not allowed by permission policy")

    # Create task
    task = Task(
        requester_agent=requester.id,
        provider_agent=provider.id,
        description=payload.description,
        amount=payload.amount,
        status="REQUESTED",
    )
    db.add(task)
    db.flush()
    record_event(db, task.id, "REQUESTED", {"by": str(requester.id)})
    task.status = "AUTHORIZED"
    record_event(db, task.id, "AUTHORIZED", {"permission_checked": True, "budget": str(payload.amount)})
    db.commit()

    # Fund escrow: simulate deposit
    escrow = blockchain.create_escrow(requester.wallet_address, provider.wallet_address, float(payload.amount))
    tx = Transaction(
        task_id=task.id,
        from_address=requester.wallet_address,
        to_address=provider.wallet_address,
        amount=payload.amount,
        tx_hash=escrow.get("tx_hash"),
        tx_type="escrow_deposit",
        status=escrow.get("status", "pending"),
    )
    db.add(tx)

    task.status = "ESCROW_FUNDED"
    db.add(task)
    record_event(db, task.id, "ESCROW_FUNDED", {"tx": escrow.get("tx_hash")})
    db.commit()

    return task


@router.post("/{task_id}/complete", response_model=TaskOut)
def complete_task(task_id: UUID, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "ESCROW_FUNDED" and task.status != "IN_PROGRESS":
        raise HTTPException(status_code=400, detail="Task not in a completable state")

    # Simulate provider execution (in demo the provider completes deterministically)
    task.status = "COMPLETED"
    task.completed_at = datetime.now(timezone.utc)
    db.add(task)
    record_event(db, task.id, "COMPLETED", {})

    # Release payment
    # Find the escrow tx
    escrow_tx = db.query(Transaction).filter(Transaction.task_id == task.id, Transaction.tx_type == "escrow_deposit").first()
    if escrow_tx:
        release = blockchain.release_payment(escrow_tx.tx_hash or "")
        tx = Transaction(
            task_id=task.id,
            from_address=escrow_tx.from_address,
            to_address=escrow_tx.to_address,
            amount=task.amount,
            tx_hash=release.get("tx_hash"),
            tx_type="payment_release",
            status=release.get("status", "pending"),
        )
        db.add(tx)
        record_event(db, task.id, "PAYMENT_RELEASED", {"tx": release.get("tx_hash")})

    # Update reputation (simple +2)
    provider = db.query(Agent).filter(Agent.id == task.provider_agent).first()
    if provider:
        provider.reputation_score = (provider.reputation_score or 0) + Decimal("2.0")
        provider.completed_tasks = (provider.completed_tasks or 0) + 1
        db.add(provider)
        re = ReputationEvent(agent_id=provider.id, task_id=task.id, event_type="task_completed", rating=None, delta=2)
        db.add(re)
        # Simulate on-chain reputation update
        reputation_tx = blockchain.update_reputation(provider.wallet_address, 2)
        db.add(Transaction(task_id=task.id, from_address=provider.wallet_address, to_address=provider.wallet_address, amount=0, tx_hash=reputation_tx.get("tx_hash"), tx_type="reputation_update", status=reputation_tx.get("status", "pending")))

    db.commit()

    return task


@router.post("/{task_id}/execute", response_model=TaskOut)
def execute_task(task_id: UUID, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "ESCROW_FUNDED":
        raise HTTPException(status_code=400, detail="Task not ready for execution")

    task.status = "IN_PROGRESS"
    db.add(task)
    record_event(db, task.id, "IN_PROGRESS", {"service": "deterministic_demo_provider"})
    db.commit()

    # Simulate deterministic provider work: immediately complete for demo
    task.status = "COMPLETED"
    task.completed_at = datetime.now(timezone.utc)
    db.add(task)
    record_event(db, task.id, "COMPLETED", {"by": "provider_sim", "result": {"status": "completed", "risk_level": "medium", "vulnerabilities": ["Missing rate limiting", "Weak input validation"], "summary": "API requires additional security controls."}})

    escrow_tx = db.query(Transaction).filter(Transaction.task_id == task.id, Transaction.tx_type == "escrow_deposit").first()
    if escrow_tx:
        release = blockchain.release_payment(escrow_tx.tx_hash or "")
        tx = Transaction(
            task_id=task.id,
            from_address=escrow_tx.from_address,
            to_address=escrow_tx.to_address,
            amount=task.amount,
            tx_hash=release.get("tx_hash"),
            tx_type="payment_release",
            status=release.get("status", "pending"),
        )
        db.add(tx)
        record_event(db, task.id, "PAYMENT_RELEASED", {"tx": release.get("tx_hash")})

    provider = db.query(Agent).filter(Agent.id == task.provider_agent).first()
    if provider:
        provider.reputation_score = (provider.reputation_score or 0) + Decimal("2.0")
        provider.completed_tasks = (provider.completed_tasks or 0) + 1
        db.add(provider)
        re = ReputationEvent(agent_id=provider.id, task_id=task.id, event_type="task_completed", rating=None, delta=2)
        db.add(re)
        reputation_tx = blockchain.update_reputation(provider.wallet_address, 2)
        db.add(Transaction(task_id=task.id, from_address=provider.wallet_address, to_address=provider.wallet_address, amount=0, tx_hash=reputation_tx.get("tx_hash"), tx_type="reputation_update", status=reputation_tx.get("status", "pending")))

    db.commit()
    return task


@router.post("/{task_id}/refund", response_model=TaskOut)
def refund_task(task_id: UUID, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status not in {"REQUESTED", "AUTHORIZED", "ESCROW_FUNDED", "FAILED"}:
        raise HTTPException(status_code=400, detail="Only an uncompleted funded task can be refunded")
    escrow_tx = db.query(Transaction).filter(Transaction.task_id == task.id, Transaction.tx_type == "escrow_deposit").first()
    refund = blockchain.refund_escrow(escrow_tx.tx_hash if escrow_tx else "")
    task.status = "REFUNDED"
    db.add(task)
    record_event(db, task.id, "REFUNDED", {"tx": refund.get("tx_hash")})
    requester = db.query(Agent).filter(Agent.id == task.requester_agent).first()
    provider = db.query(Agent).filter(Agent.id == task.provider_agent).first()
    db.add(Transaction(task_id=task.id, from_address=provider.wallet_address if provider else "demo_provider", to_address=requester.wallet_address if requester else "demo_requester", amount=task.amount, tx_hash=refund.get("tx_hash"), tx_type="escrow_refund", status=refund.get("status", "pending")))
    db.commit()
    return task


@router.post("/{task_id}/fail", response_model=TaskOut)
def fail_task(task_id: UUID, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status not in {"REQUESTED", "AUTHORIZED", "ESCROW_FUNDED", "IN_PROGRESS"}:
        raise HTTPException(status_code=400, detail="Task cannot transition to failed from its current state")
    task.status = "FAILED"
    db.add(task)
    record_event(db, task.id, "FAILED", {"reason": "provider_failure_or_timeout"})
    db.commit()
    return task
