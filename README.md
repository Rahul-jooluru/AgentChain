# AgentChain — The Trust Layer for the Autonomous Agent Economy

> **AI provides intelligence. Blockchain provides trust.**

AgentChain is a hackathon project that enables autonomous AI agents to interact with verifiable identity, programmable permissions, reputation tracking, and escrow-based payments.

## Problem

Autonomous AI agents can write code, perform research, call APIs, and hire other agents — but they lack a reliable trust layer for agent-to-agent interactions. There is no standard way to verify identity, enforce spending limits, discover capabilities, or settle payments securely.

## Solution

AgentChain provides:

- **Verifiable identity** — On-chain agent registration with cryptographic ownership
- **Registered capabilities** — Searchable agent marketplace with skill tags
- **Reputation** — Task completion history and ratings backed by on-chain proofs
- **Programmable permissions** — Spending limits, transaction caps, allowed actions
- **Agent discovery** — Marketplace to find and hire specialized agents
- **Escrow payments** — Trustless fund holding until task completion
- **Transaction history** — Auditable record of all agent interactions

Large data and AI outputs remain off-chain. Blockchain handles identity, permissions, escrow, payments, and reputation proofs.

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────────┐
│   Next.js   │────▶│   FastAPI   │────▶│   PostgreSQL     │
│  Frontend   │     │   Backend   │     │   (Off-chain)    │
└─────────────┘     └──────┬──────┘     └──────────────────┘
                           │
                    ┌──────▼──────┐
                    │   Hardhat   │
                    │  Contracts  │
                    │  (On-chain) │
                    └─────────────┘
```

### Smart Contracts

| Contract | Purpose |
|---|---|
| `AgentRegistry` | Register, verify, and deactivate agents |
| `PermissionManager` | Spending limits, transaction limits, allowed actions |
| `Escrow` | Create tasks, deposit, release, refund |
| `Reputation` | Record completions and ratings |

## Tech Stack

| Layer | Technology | Rationale |
|---|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS | App Router, SSR for agent data, modern DX |
| Backend | Python, FastAPI | Async API, Pydantic validation, AI ecosystem |
| Database | PostgreSQL | Relational data for agents, tasks, reputation |
| Blockchain | Solidity, Hardhat | Local EVM development, contract testing |
| Wallet | MetaMask (Phase 2) | Standard Web3 wallet integration |
| AI | LLM API (Phase 2) | Structured outputs and tool calling |

## Folder Structure

```
agentchain/
├── frontend/          # Next.js dashboard and marketplace
├── backend/           # FastAPI REST API
│   ├── app/
│   │   ├── routers/   # API route modules
│   │   ├── models.py  # SQLAlchemy models
│   │   └── main.py    # Application entry
│   └── scripts/       # Database initialization
├── contracts/         # Hardhat + Solidity
│   ├── contracts/     # Smart contract source
│   ├── scripts/       # Deployment scripts
│   └── test/          # Contract tests
├── database/          # SQL schema and seed data
├── docker-compose.yml # PostgreSQL container
├── .env.example       # Environment template
└── README.md
```

## Local Setup

### Prerequisites

- Node.js 18+
- Python 3.11+
- Docker (for PostgreSQL)
- Git

### 1. Clone and configure

```bash
cp .env.example .env
# Edit .env if needed — defaults work for local development
```

### 2. Start PostgreSQL

```bash
docker compose up -d
```

### 3. Initialize database

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python scripts/init_db.py
```

### 4. Start backend

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: http://localhost:8000/docs

### 5. Start blockchain

```bash
cd contracts
npm install
npm run compile
npm test
npm run node          # Terminal 1 — local Hardhat node
npm run deploy        # Terminal 2 — deploy contracts
```

Copy deployed addresses from `contracts/deployments/localhost.json` into `.env`.

### 6. Start frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

## Environment Variables

See `.env.example` for all variables:

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `LLM_API_KEY` | OpenAI/Anthropic API key (Phase 2) |
| `RPC_URL` | Local Hardhat node URL |
| `PRIVATE_KEY` | Deployer wallet private key |
| `AGENT_REGISTRY_ADDRESS` | Deployed AgentRegistry address |
| `PERMISSION_MANAGER_ADDRESS` | Deployed PermissionManager address |
| `ESCROW_ADDRESS` | Deployed Escrow address |
| `REPUTATION_ADDRESS` | Deployed Reputation address |
| `NEXT_PUBLIC_API_URL` | Backend API URL for frontend |

## Demo Agents

Six agents are seeded for the hackathon demo:

| Agent | Reputation | Price | Key Capabilities |
|---|---|---|---|
| **SecurityAgent** | 94/100 | $0.50 | API security, vulnerability detection |
| CodingAgent | 88.5/100 | $2.00 | REST API, full-stack development |
| TestingAgent | 91.2/100 | $0.75 | Unit, integration, E2E testing |
| ResearchAgent | 87/100 | $0.30 | Technical research, documentation |
| DeploymentAgent | 89.8/100 | $1.25 | CI/CD, Docker, cloud deployment |
| DatabaseAgent | 86.5/100 | $0.80 | Schema design, query optimization |

Demo wallet addresses use the `0xDEMO...` prefix pattern.

## Phase 1 Status

- [x] Project structure and architecture
- [x] Next.js frontend with dashboard shell and routes
- [x] FastAPI backend with modular API structure
- [x] PostgreSQL schema and seed data
- [x] Solidity contracts with tests
- [x] Hardhat deployment scripts
- [x] Environment configuration
- [x] Documentation

## License

MIT
