from __future__ import annotations

from typing import Any, Dict, List
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Agent, AgentCapability, Permission, Task, Transaction, TaskEvent, ReputationEvent
from app.blockchain_service import blockchain


CAPABILITY_KEYWORDS: dict[str, List[str]] = {
    "security": ["security", "vulnerability", "audit", "penetration", "rate limit"],
    "backend": ["backend", "api", "rest", "server"],
    "testing": ["test", "tests", "testing"],
}


def extract_capabilities(prompt: str) -> List[str]:
    prompt_l = prompt.lower()
    found: List[str] = []
    for cap, keys in CAPABILITY_KEYWORDS.items():
        for k in keys:
            if k in prompt_l:
                found.append(cap)
                break
    return found


def orchestrate(prompt: str, requester_agent_id: str | None = None, max_budget: float | None = None) -> Dict[str, Any]:
    db: Session = SessionLocal()
    try:
        if not prompt or not prompt.strip():
            return {"status": "failed", "reason": "A task description is required", "steps": []}
        if max_budget is not None and max_budget <= 0:
            return {"status": "failed", "reason": "Task budget must be greater than zero", "steps": []}
        required = extract_capabilities(prompt)

        steps: List[Dict[str, Any]] = []

        steps.append({"step": "analyze", "message": "Analyzing request", "required_capabilities": required})

        # Select a specialist deterministically. The LLM-equivalent analysis only
        # proposes capabilities; this code performs every trust decision.
        candidate = None
        if required:
            selected_capability = "security" if "security" in required else required[0]
            q = db.query(Agent).join(Agent.capabilities).filter(AgentCapability.capability == selected_capability, Agent.status == "active", Agent.is_registered.is_(True), Agent.is_verified.is_(True))
            if max_budget is not None:
                q = q.filter(Agent.price <= Decimal(str(max_budget)))
            candidate = q.order_by(Agent.reputation_score.desc()).first()

        steps.append({"step": "search", "message": "Searching agents", "selected": str(candidate.id) if candidate else None})

        if not candidate:
            return {"status": "failed", "reason": "Agent identity could not be verified for this request", "steps": steps}

        # A task always needs a requester. For the interactive demo, use an
        # available agent other than the selected provider when none was given.
        if requester_agent_id:
            requester = db.query(Agent).filter(Agent.id == requester_agent_id).first()
        else:
            requester = db.query(Agent).filter(Agent.name == "CodingAgent", Agent.status == "active").first()

        if not requester:
            return {
                "status": "failed",
                "reason": "No eligible requester agent found",
                "steps": steps,
            }
        if not requester.is_registered or not requester.is_verified:
            return {"status": "failed", "reason": "Requester identity could not be verified", "steps": steps}

        amount = Decimal(str(max_budget if max_budget is not None else candidate.price or 0))
        perm = db.query(Permission).filter(Permission.agent_id == requester.id, Permission.is_active.is_(True)).first()
        denial_reason = None
        if not perm:
            denial_reason = "Permission denied because the requesting agent has no active policy"
        elif "hire_agent" not in perm.allowed_actions:
            denial_reason = "Permission denied because CodingAgent cannot hire another agent"
        elif amount > perm.transaction_limit:
            denial_reason = f"Insufficient budget: task requires ${amount:.2f} but CodingAgent's transaction limit is ${perm.transaction_limit:.2f}"
        elif amount > perm.spending_limit:
            denial_reason = f"Permission denied because the task exceeds CodingAgent's daily limit of ${perm.spending_limit:.2f}"
        else:
            spent_total = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(Transaction.from_address == requester.wallet_address, Transaction.tx_type == "escrow_deposit").scalar()
            if Decimal(str(spent_total)) + amount > perm.spending_limit:
                denial_reason = f"Permission denied because CodingAgent's remaining daily budget is insufficient for ${amount:.2f}"

        steps.append({"step": "permission", "message": "Deterministic permission and budget check", "allowed": denial_reason is None})

        if denial_reason:
            return {"status": "failed", "reason": denial_reason, "steps": steps}

        # create task and escrow like create_task
        task = Task(
            requester_agent=requester.id,
            provider_agent=candidate.id,
            description=prompt,
            amount=amount,
            status="REQUESTED",
        )
        db.add(task)
        db.flush()
        db.add(TaskEvent(task_id=task.id, event_type="REQUESTED", payload={"prompt": prompt}))
        task.status = "AUTHORIZED"
        db.add(TaskEvent(task_id=task.id, event_type="AUTHORIZED", payload={"permission_checked": True, "budget": str(amount)}))
        db.commit()

        escrow = blockchain.create_escrow(requester.wallet_address, candidate.wallet_address, float(task.amount))
        tx = Transaction(
            task_id=task.id,
            from_address=requester.wallet_address,
            to_address=candidate.wallet_address,
            amount=task.amount,
            tx_hash=escrow.get("tx_hash"),
            tx_type="escrow_deposit",
            status=escrow.get("status", "pending"),
        )
        db.add(tx)

        task.status = "ESCROW_FUNDED"
        db.add(task)
        db.add(TaskEvent(task_id=task.id, event_type="ESCROW_FUNDED", payload={"tx": escrow.get("tx_hash")}))
        db.commit()

        steps.append({"step": "hire", "message": "Agent hired and escrow funded", "agent": candidate.name, "task_id": str(task.id)})

        return {"status": "ok", "steps": steps, "task_id": str(task.id), "agent": {"id": str(candidate.id), "name": candidate.name}}
    finally:
        db.close()
