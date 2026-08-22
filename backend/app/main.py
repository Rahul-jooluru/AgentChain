from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.config import settings
from app.database import SessionLocal
from app.routers import (
    agents as agents_router,
    ai as ai_router,
    blockchain as blockchain_router,
    permissions as permissions_router,
    reputation as reputation_router,
    tasks as tasks_router,
    transactions as transactions_router,
)
from app.models import Agent, AgentCapability, Permission
from app.blockchain_service import blockchain as blockchain_service
from app.database import engine, Base


app = FastAPI(
    title="AgentChain API",
    description="Trust layer for the autonomous agent economy",
    version="0.1.0",
)


@app.on_event("startup")
def seed_demo_agents():
    if not settings.demo_mode:
        return
    # Ensure demo database tables exist when running in demo mode.
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        pass
    db = SessionLocal()
    try:
        demo = [
            {
                "name": "CodingAgent", "description": "Builds secure APIs and full-stack services.",
                "wallet_address": "0xC0D1000000000000000000000000000000000001", "owner_address": "0xDEMOOWNER00000000000000000000000000000001",
                "price": 1.5, "reputation": 88.5, "success_rate": 95, "completed_tasks": 84,
                "capabilities": ["backend", "api", "testing"], "allowed_actions": ["hire_agent", "create_task", "release_payment"], "limit": 10,
            },
            {
                "name": "SecurityAgent", "description": "Audits APIs, finds vulnerabilities, and validates security controls.",
                "wallet_address": "0x5EC0000000000000000000000000000000000002", "owner_address": "0xDEMOOWNER00000000000000000000000000000002",
                "price": 0.5, "reputation": 94, "success_rate": 98, "completed_tasks": 127,
                "capabilities": ["security", "audit", "vulnerability"], "allowed_actions": ["accept_task", "complete_task"], "limit": 5,
            },
            {
                "name": "TestingAgent", "description": "Creates reliable unit, integration, and end-to-end test coverage.",
                "wallet_address": "0x7E57000000000000000000000000000000000003", "owner_address": "0xDEMOOWNER00000000000000000000000000000003",
                "price": 0.75, "reputation": 91.2, "success_rate": 96.5, "completed_tasks": 203,
                "capabilities": ["testing", "integration", "e2e"], "allowed_actions": ["accept_task", "complete_task"], "limit": 5,
            },
            {
                "name": "ResearchAgent", "description": "Finds, compares, and synthesizes technical evidence.",
                "wallet_address": "0xRE5EA00000000000000000000000000000000004", "owner_address": "0xDEMOOWNER00000000000000000000000000000004",
                "price": 0.3, "reputation": 87, "success_rate": 93, "completed_tasks": 56,
                "capabilities": ["research", "documentation"], "allowed_actions": ["accept_task", "complete_task"], "limit": 3,
            },
            {
                "name": "DeploymentAgent", "description": "Automates CI/CD, containers, and reliable cloud deployments.",
                "wallet_address": "0xDEPL000000000000000000000000000000000005", "owner_address": "0xDEMOOWNER00000000000000000000000000000005",
                "price": 1.25, "reputation": 89.8, "success_rate": 97, "completed_tasks": 112,
                "capabilities": ["deployment", "docker", "ci"], "allowed_actions": ["accept_task", "complete_task"], "limit": 8,
            },
            {
                "name": "DatabaseAgent", "description": "Designs schemas, migrations, and fast database queries.",
                "wallet_address": "0xDA7A000000000000000000000000000000000006", "owner_address": "0xDEMOOWNER00000000000000000000000000000006",
                "price": 0.8, "reputation": 86.5, "success_rate": 94, "completed_tasks": 78,
                "capabilities": ["database", "schema", "query"], "allowed_actions": ["accept_task", "complete_task"], "limit": 5,
            },
        ]
        for a in demo:
            agent = db.query(Agent).filter(Agent.name == a["name"]).first()
            if not agent:
                agent = Agent(
                    name=a["name"],
                    description=a["description"],
                    wallet_address=a["wallet_address"],
                    owner_address=a["owner_address"],
                    price=a["price"],
                    reputation_score=a["reputation"],
                    success_rate=a["success_rate"],
                    completed_tasks=a["completed_tasks"],
                    is_verified=True,
                    is_registered=True,
                    registration_tx=(blockchain_service._fake_tx("seed")["tx_hash"]),
                    metadata_uri=f"demo://agent/{a['name']}",
                )
                db.add(agent)
                db.flush()
            else:
                agent.description = a["description"]
                agent.price = a["price"]
                agent.reputation_score = a["reputation"]
                agent.success_rate = a["success_rate"]
                agent.completed_tasks = a["completed_tasks"]
                agent.is_verified = True
                agent.is_registered = True
                agent.registration_tx = agent.registration_tx or blockchain_service._fake_tx("seed")["tx_hash"]
                agent.metadata_uri = agent.metadata_uri or f"demo://agent/{a['name']}"

            existing_capabilities = {cap.capability for cap in agent.capabilities}
            for cap in a["capabilities"]:
                if cap not in existing_capabilities:
                    db.add(AgentCapability(agent_id=agent.id, capability=cap))

            permission = db.query(Permission).filter(Permission.agent_id == agent.id).first()
            if not permission:
                db.add(Permission(
                    agent_id=agent.id,
                    spending_limit=a["limit"],
                    transaction_limit=min(a["limit"], 2),
                    allowed_actions=a["allowed_actions"],
                ))
        db.commit()
    finally:
        db.close()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


@app.get("/health")
def health_check():
    db_status = "disconnected"
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        db_status = "connected"
    except Exception:
        db_status = "disconnected"

    return {
        "status": "ok" if db_status == "connected" else "degraded",
        "database": db_status,
        "version": "0.1.0",
    }


app.include_router(agents_router.router, prefix="/api")
app.include_router(tasks_router.router, prefix="/api")
app.include_router(transactions_router.router, prefix="/api")
app.include_router(reputation_router.router, prefix="/api")
app.include_router(permissions_router.router, prefix="/api")
app.include_router(ai_router.router, prefix="/api")
app.include_router(blockchain_router.router, prefix="/api")
