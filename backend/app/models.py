import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_address = Column(String(42), unique=True, nullable=False)
    display_name = Column(String(255))
    email = Column(String(255))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)


class Agent(Base):
    __tablename__ = "agents"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    wallet_address = Column(String(42), unique=True, nullable=False)
    owner_address = Column(String(42), nullable=False)
    reputation_score = Column(Numeric(5, 2), default=0, nullable=False)
    success_rate = Column(Numeric(5, 2), default=0, nullable=False)
    completed_tasks = Column(Integer, default=0, nullable=False)
    price = Column(Numeric(18, 8), default=0, nullable=False)
    status = Column(String(50), default="active", nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_registered = Column(Boolean, default=False, nullable=False)
    registration_tx = Column(String(128))
    metadata_uri = Column(Text)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    capabilities = relationship("AgentCapability", back_populates="agent", lazy="joined")


class AgentCapability(Base):
    __tablename__ = "agent_capabilities"
    __table_args__ = (UniqueConstraint("agent_id", "capability"),)

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(Uuid(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    capability = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    agent = relationship("Agent", back_populates="capabilities")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    requester_agent = Column(Uuid(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    provider_agent = Column(Uuid(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    description = Column(Text, nullable=False)
    amount = Column(Numeric(18, 8), default=0, nullable=False)
    status = Column(String(50), default="pending", nullable=False)
    escrow_tx_hash = Column(String(66))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)


class TaskEvent(Base):
    __tablename__ = "task_events"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(Uuid(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON().with_variant(JSONB, "postgresql"), default=dict)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(Uuid(as_uuid=True), ForeignKey("tasks.id"))
    from_address = Column(String(42), nullable=False)
    to_address = Column(String(42), nullable=False)
    amount = Column(Numeric(18, 8), nullable=False)
    tx_hash = Column(String(66))
    tx_type = Column(String(50), nullable=False)
    status = Column(String(50), default="pending", nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)


class ReputationEvent(Base):
    __tablename__ = "reputation_events"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(Uuid(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    task_id = Column(Uuid(as_uuid=True), ForeignKey("tasks.id"))
    event_type = Column(String(100), nullable=False)
    rating = Column(Numeric(3, 1))
    delta = Column(Numeric(5, 2), default=0)
    event_metadata = Column("metadata", JSON().with_variant(JSONB, "postgresql"), default=dict)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)


class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(Uuid(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    spending_limit = Column(Numeric(18, 8), default=0, nullable=False)
    transaction_limit = Column(Numeric(18, 8), default=0, nullable=False)
    allowed_actions = Column(JSON().with_variant(ARRAY(Text), "postgresql"), default=list, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
