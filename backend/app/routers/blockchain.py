"""Blockchain interaction module (Phase 1 foundation)."""

from fastapi import APIRouter

from app.config import settings

router = APIRouter(prefix="/blockchain", tags=["blockchain"])


@router.get("/status")
def blockchain_status():
    contracts = {
        "agentRegistry": settings.agent_registry_address or None,
        "permissionManager": settings.permission_manager_address or None,
        "escrow": settings.escrow_address or None,
        "reputation": settings.reputation_address or None,
    }
    return {
        "rpcUrl": settings.rpc_url,
        "connected": bool(settings.rpc_url),
        "contracts": contracts,
    }
