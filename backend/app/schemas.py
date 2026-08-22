from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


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
    is_registered: bool = False
    registration_tx: str | None = None
    metadata_uri: str | None = None


class AgentListOut(BaseModel):
    agents: list[AgentOut]
    total: int


class AgentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = Field(default=None, max_length=4000)
    wallet_address: str = Field(min_length=4, max_length=42)
    owner_address: str = Field(min_length=4, max_length=42)
    price: Decimal | float = Field(default=0, ge=0)
    capabilities: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("name", "wallet_address", "owner_address")
    @classmethod
    def strip_required_fields(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Field cannot be blank")
        return value

    @field_validator("capabilities")
    @classmethod
    def normalize_capabilities(cls, values: list[str]) -> list[str]:
        normalized = list(dict.fromkeys(value.strip().lower() for value in values if value.strip()))
        if not normalized:
            raise ValueError("At least one capability is required")
        return normalized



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


class TaskCreate(BaseModel):
    requester_agent: UUID
    provider_agent: UUID
    description: str
    amount: Decimal
    required_capability: str | None = None


class TaskEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    task_id: UUID
    event_type: str
    payload: dict
    created_at: datetime


class PermissionUpdate(BaseModel):
    spending_limit: Decimal = Field(ge=0)
    transaction_limit: Decimal = Field(ge=0)
    allowed_actions: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("allowed_actions")
    @classmethod
    def normalize_actions(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(value.strip().lower() for value in values if value.strip()))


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
