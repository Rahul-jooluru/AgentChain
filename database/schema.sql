-- AgentChain Phase 1 Schema
-- PostgreSQL 14+

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ─── Users ────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    wallet_address  VARCHAR(42) NOT NULL UNIQUE,
    display_name    VARCHAR(255),
    email           VARCHAR(255),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── Agents ───────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS agents (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            VARCHAR(255) NOT NULL,
    description     TEXT,
    wallet_address  VARCHAR(42) NOT NULL UNIQUE,
    owner_address   VARCHAR(42) NOT NULL,
    reputation_score NUMERIC(5,2) NOT NULL DEFAULT 0.00,
    success_rate    NUMERIC(5,2) NOT NULL DEFAULT 0.00,
    completed_tasks INTEGER NOT NULL DEFAULT 0,
    price           NUMERIC(18,8) NOT NULL DEFAULT 0.00,
    status          VARCHAR(50) NOT NULL DEFAULT 'active',
    is_verified     BOOLEAN NOT NULL DEFAULT FALSE,
    is_registered   BOOLEAN NOT NULL DEFAULT FALSE,
    registration_tx VARCHAR(128),
    metadata_uri    TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Keep existing local databases compatible when the app is upgraded.
ALTER TABLE agents ADD COLUMN IF NOT EXISTS is_registered BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE agents ADD COLUMN IF NOT EXISTS registration_tx VARCHAR(128);
ALTER TABLE agents ADD COLUMN IF NOT EXISTS metadata_uri TEXT;

CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);
CREATE INDEX IF NOT EXISTS idx_agents_reputation ON agents(reputation_score DESC);

-- ─── Agent Capabilities ───────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS agent_capabilities (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id    UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    capability  VARCHAR(255) NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(agent_id, capability)
);

CREATE INDEX IF NOT EXISTS idx_agent_capabilities_agent ON agent_capabilities(agent_id);

-- ─── Tasks ────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tasks (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    requester_agent UUID NOT NULL REFERENCES agents(id),
    provider_agent  UUID NOT NULL REFERENCES agents(id),
    description     TEXT NOT NULL,
    amount          NUMERIC(18,8) NOT NULL DEFAULT 0.00,
    status          VARCHAR(50) NOT NULL DEFAULT 'pending',
    escrow_tx_hash  VARCHAR(66),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at    TIMESTAMPTZ,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_requester ON tasks(requester_agent);
CREATE INDEX IF NOT EXISTS idx_tasks_provider ON tasks(provider_agent);

-- ─── Task Events ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS task_events (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id     UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    event_type  VARCHAR(100) NOT NULL,
    payload     JSONB DEFAULT '{}',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_task_events_task ON task_events(task_id);

-- ─── Transactions ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS transactions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id         UUID REFERENCES tasks(id),
    from_address    VARCHAR(42) NOT NULL,
    to_address      VARCHAR(42) NOT NULL,
    amount          NUMERIC(18,8) NOT NULL,
    tx_hash         VARCHAR(66),
    tx_type         VARCHAR(50) NOT NULL,
    status          VARCHAR(50) NOT NULL DEFAULT 'pending',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_transactions_task ON transactions(task_id);
CREATE INDEX IF NOT EXISTS idx_transactions_from ON transactions(from_address);

-- ─── Reputation Events ────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS reputation_events (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id        UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    task_id         UUID REFERENCES tasks(id),
    event_type      VARCHAR(100) NOT NULL,
    rating          NUMERIC(3,1),
    delta           NUMERIC(5,2) DEFAULT 0.00,
    metadata        JSONB DEFAULT '{}',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_reputation_events_agent ON reputation_events(agent_id);

-- ─── Permissions ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS permissions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id            UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    spending_limit      NUMERIC(18,8) NOT NULL DEFAULT 0.00,
    transaction_limit   NUMERIC(18,8) NOT NULL DEFAULT 0.00,
    allowed_actions     TEXT[] NOT NULL DEFAULT '{}',
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_permissions_agent ON permissions(agent_id);
