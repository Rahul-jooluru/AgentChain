"""AI orchestration endpoints (Phase 2)."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.ai.orchestrator import orchestrate

router = APIRouter(prefix="/ai", tags=["ai"])


class OrchestrateIn(BaseModel):
    prompt: str
    requester_agent_id: str | None = None
    max_budget: float | None = None


@router.post("/orchestrate")
def ai_orchestrate(payload: OrchestrateIn):
    result = orchestrate(payload.prompt, payload.requester_agent_id, payload.max_budget)
    if result.get("status") == "failed":
        raise HTTPException(status_code=400, detail=result)
    return result


@router.get("/status")
def ai_status():
    return {"status": "ready", "mode": "demo"}
