"""AI orchestration module (Phase 2)."""

from fastapi import APIRouter

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/status")
def ai_status():
    return {
        "status": "not_configured",
        "message": "AI orchestration will be implemented in Phase 2",
    }
