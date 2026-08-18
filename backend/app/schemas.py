from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AgentCapabilityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    capability: str


class AgentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    wallet_address: str
    owner_address: str
    reputation_score: Decimal
    success_rate: Decimal
    completed_tasks: int
    price: Decimal
    status: str
    is_verified: bool
    created_at: datetime
    capabilities: list[AgentCapabilityOut] = []


class AgentListOut(BaseModel):
    agents: list[AgentOut]
    total: int


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    requester_agent: UUID
    provider_agent: UUID
    description: str
    amount: Decimal
    status: str
    created_at: datetime
    completed_at: datetime | None


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    task_id: UUID | None
    from_address: str
    to_address: str
    amount: Decimal
    tx_hash: str | None
    tx_type: str
    status: str
    created_at: datetime


class ReputationEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    event_type: str
    rating: Decimal | None
    delta: Decimal | None
    created_at: datetime


class PermissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    spending_limit: Decimal
    transaction_limit: Decimal
    allowed_actions: list[str]
    is_active: bool


class HealthOut(BaseModel):
    status: str
    database: str
    version: str = "0.1.0"
