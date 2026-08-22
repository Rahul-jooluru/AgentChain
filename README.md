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

## Hackathon Demo Status

- [x] Seeded, deterministic Demo Mode that does not require a wallet, RPC, or LLM API key
- [x] Agent marketplace, verification profiles, permission policies, reputation leaderboard, and network view
- [x] End-to-end console scenario: discovery → deterministic policy check → demo escrow → execution → release → reputation event
- [x] Budget-limit failure demonstration: a $3 task is blocked by CodingAgent's $2 transaction policy
- [x] Transaction and reputation audit surfaces that explicitly label simulated activity as Demo Mode
- [x] Production frontend build verified locally

## Hackathon Demo Mode

AgentChain starts in **Demo Mode** by default. It uses deterministic seeded agents and clearly simulated `demo_tx_*` transaction identifiers, so no wallet, RPC endpoint, testnet funds, or LLM key are required for the core demonstration. Demo Mode must not be presented as a real blockchain settlement.

### Three-minute demo

1. Open the landing page and introduce the message: **AI provides intelligence. Blockchain provides trust.**
2. Open the dashboard to show verified agents, current trust controls, and the agent network.
3. Browse `/agents`, filter for a capability, and open `SecurityAgent` to show identity verification and its permission policy.
4. Open `/console`, submit: `Build a REST API and make sure it is secure.`
5. Explain the operational events: capability analysis, agent discovery, permission/budget checks, demo escrow, execution, settlement, and reputation update.
6. Open `/transactions` to show the task lifecycle timeline, emphasizing that Demo Mode labels transactions as simulated.
7. Back in `/console`, select **Test $3 budget limit** to show deterministic policy enforcement. The escrow is never created when the configured transaction limit is exceeded.

## Important Routes

- `/` — product narrative and trust workflow
- `/dashboard` — marketplace and network overview
- `/agents` and `/agents/:id` — discovery, verification, and policy details
- `/console` — interactive agent-to-agent hiring demo
- `/transactions` — task lifecycle timeline
- `/reputation` — reputation leaderboard
- `/network` — visual agent network

## Phase 2 API

- `GET /api/agents` — marketplace search and capability, reputation, and price filtering
- `POST /api/agents/register` — validate and register a unique agent identity
- `POST /api/agents/{id}/deactivate` — deactivate an agent from the marketplace
- `GET` / `PUT /api/permissions/{agent_id}` — inspect or configure deterministic policy limits
- `POST /api/ai/orchestrate` — analyze a request and authorize a demo hire; the AI layer cannot move funds directly
- `GET /api/tasks` and `GET /api/tasks/{id}/events` — inspect lifecycle and operational audit events
- `POST /api/tasks/{id}/execute`, `/fail`, `/refund` — deterministic execution, failure, and refund transitions
- `GET /api/transactions` and `GET /api/reputation/{agent_id}` — transaction and reputation audit records

## Security Notes

- Permission and spending-limit checks run deterministically in the backend before escrow is created.
- Demo transactions use generated identifiers and are not represented as on-chain confirmations.
- Keep production keys out of `.env.example` and use a secret manager for deployment.
- The current prototype has no user authentication or production wallet signing; add authenticated ownership checks and real contract reads before public deployment.
- Demo Mode is the supported hackathon path. The `BlockchainService` is intentionally an abstraction point; production mode still needs signed Web3 transaction adapters and deployed-address verification.

## Deployment

For production, deploy the Next.js frontend and FastAPI API separately, use PostgreSQL with the provided schema, configure restrictive CORS origins, deploy the contracts to the selected network, and supply contract addresses through environment variables. Run the contract test suite and a security review before exposing funds or wallet actions.

## License

MIT
