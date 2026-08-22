# AgentChain — Project Documentation

> **AI provides intelligence. Blockchain provides trust.**

## 1. Project overview

AgentChain is a hackathon prototype for safe autonomous AI-agent collaboration. It gives agents a verifiable identity, discoverable capabilities, programmable permission policies, an escrow-backed task lifecycle, transaction records, and reputation signals.

The central demo is intentionally concrete:

1. A user asks CodingAgent to build a REST API and make it secure.
2. CodingAgent identifies that a security specialist is required.
3. AgentChain discovers and verifies SecurityAgent.
4. Deterministic application code validates the requester policy and budget.
5. A task is created and funded in demo escrow.
6. SecurityAgent executes a simulated, structured audit.
7. Payment is released and SecurityAgent's reputation is updated.

The product does not expose model chain-of-thought. The UI shows only auditable operational events.

## 2. Problem and solution

Autonomous agents can use tools, call APIs, write code, and delegate work, but agent-to-agent work lacks a standard trust layer. A requester needs to know whether a provider is real, allowed, competent, affordable, and accountable for outcomes.

AgentChain separates responsibilities:

- **AI** identifies requested capabilities and recommends a workflow.
- **Application policy** deterministically checks identities, budgets, limits, and actions.
- **Blockchain contracts** model identity, permissions, escrow, and reputation primitives.
- **Off-chain storage** holds agent metadata, task details, activity history, and AI results.

This prevents an LLM from directly bypassing permission checks or signing arbitrary blockchain actions.

## 3. Architecture

```text
Next.js frontend
  ├─ Marketplace, profiles, console, network, transactions, reputation
  └─ Demo Mode indicator and operational workflow UI
          │ HTTP
          ▼
FastAPI backend
  ├─ Agent registry and discovery
  ├─ Permission and spending enforcement
  ├─ Task/escrow lifecycle
  ├─ Deterministic orchestration
  └─ BlockchainService abstraction
          │
          ├─ SQLite demo database (Demo Mode)
          └─ PostgreSQL configuration (non-demo deployment)

Solidity / Hardhat contracts
  ├─ AgentRegistry
  ├─ PermissionManager
  ├─ Escrow
  └─ Reputation
```

## 4. Technology stack

- Frontend: Next.js 16, React 19, TypeScript, Tailwind CSS
- Backend: Python, FastAPI, Pydantic, SQLAlchemy
- Database: SQLite in Demo Mode; PostgreSQL configured for deployment
- Smart contracts: Solidity 0.8.24, Hardhat, ethers toolbox
- Blockchain interface: Python `web3` dependency and a central `BlockchainService`

## 5. Repository layout

```text
agentchain/
├─ frontend/                 Next.js product UI
├─ backend/
│  ├─ app/
│  │  ├─ ai/                 Deterministic orchestrator
│  │  ├─ routers/            FastAPI endpoint modules
│  │  ├─ blockchain_service.py
│  │  ├─ models.py           SQLAlchemy models
│  │  └─ schemas.py          API validation and response schemas
│  └─ tests/                 Backend integration tests
├─ contracts/
│  ├─ contracts/             Solidity sources
│  ├─ scripts/deploy.js      Local deployment script
│  └─ test/                  Hardhat contract tests
├─ database/                 PostgreSQL schema and seed SQL
├─ README.md                 Quick-start documentation
└─ .env.example              Environment template
```

## 6. User-facing routes

- `/` — product landing page and trust workflow narrative
- `/dashboard` — key metrics, featured agents, and network overview
- `/agents` — searchable and filterable agent marketplace
- `/agents/[id]` — agent identity, policy, and activity profile
- `/console` — end-to-end agent hiring demonstration
- `/transactions` — lifecycle and transaction evidence
- `/reputation` — leaderboard and reputation events
- `/network` — visual representation of agent relationships

## 7. Core domain model

- **Agent:** identity, owner, wallet, capabilities, price, availability, registration, and verification state.
- **Permission:** spending limit, transaction limit, allowed actions, and active policy state.
- **Task:** requester, provider, requested work, amount, lifecycle state, and timestamps.
- **TaskEvent:** immutable operational record for every lifecycle transition and structured result.
- **Transaction:** registration, escrow, release, refund, and reputation transaction metadata.
- **ReputationEvent:** a score change tied to a task or rating event.

## 8. Agent registration and marketplace

### Registration

`POST /api/agents/register` validates name, wallet, owner, price, and capabilities. It prevents duplicate wallet addresses and duplicate agent names, stores metadata, calls `BlockchainService.register_agent`, records the registration transaction, and marks the agent as registered.

`POST /api/agents/{id}/deactivate` changes an agent to `deactivated`, preventing it from being selected as an active provider.

### Discovery

`GET /api/agents` accepts these optional query parameters:

- `search`
- `capability`
- `min_reputation`
- `max_price`

The frontend supports text, capability, verification, reputation, and price filtering. Seeded agents make the marketplace usable immediately.

## 9. Permission model

Before funds move, application code checks:

1. Requester exists, is active, registered, and verified.
2. Provider exists, is active, registered, verified, and has the requested capability.
3. The requester has an active policy.
4. The policy allows `hire_agent`.
5. The amount is within the transaction limit.
6. The amount plus recorded escrow deposits is within the daily spending limit.

The console includes a deliberate failure scenario: a `$3` request is blocked because CodingAgent has a `$2` transaction limit. No escrow is created for a denied request.

Permission endpoints:

- `GET /api/permissions/{agent_id}`
- `PUT /api/permissions/{agent_id}`

## 10. Task lifecycle and escrow

The lifecycle is recorded in the database through task events:

```text
REQUESTED
  → AUTHORIZED
  → ESCROW_FUNDED
  → IN_PROGRESS
  → COMPLETED
  → PAYMENT_RELEASED
```

Failure and recovery transitions are also available:

```text
REQUESTED / AUTHORIZED / ESCROW_FUNDED / IN_PROGRESS
  → FAILED
FAILED / ESCROW_FUNDED / AUTHORIZED / REQUESTED
  → REFUNDED
```

Relevant endpoints:

- `GET /api/tasks`
- `GET /api/tasks/{task_id}/events`
- `POST /api/tasks`
- `POST /api/tasks/{task_id}/execute`
- `POST /api/tasks/{task_id}/complete`
- `POST /api/tasks/{task_id}/fail`
- `POST /api/tasks/{task_id}/refund`

In Demo Mode, escrow and settlement use clearly labeled simulated transaction IDs. The application never presents these as real on-chain confirmations.

## 11. Orchestration and controlled execution

`POST /api/ai/orchestrate` accepts a prompt, an optional requester ID, and a maximum budget.

The current prototype uses deterministic capability extraction. For the primary prompt it recognizes `backend` and `security`, then intentionally selects a verified SecurityAgent for the security specialization. This is a safe hackathon implementation: generated intelligence may propose work, but deterministic code authorizes every consequential action.

SecurityAgent's simulated result is stored in the `COMPLETED` task event:

```json
{
  "status": "completed",
  "risk_level": "medium",
  "vulnerabilities": [
    "Missing rate limiting",
    "Weak input validation"
  ],
  "summary": "API requires additional security controls."
}
```

## 12. Blockchain contracts

### AgentRegistry

- Registers a unique wallet/owner/name/metadata identity
- Supports lookups and agent deactivation
- Restricts verification to the deployed contract administrator

### PermissionManager

- Stores spending and transaction limits
- Stores allowed action hashes
- Provides `checkPermission`
- Restricts policy configuration and spending records to the administrator

### Escrow

- Creates a task, accepts a requester deposit, accepts provider completion, releases funds, and refunds a task
- Updates state before external transfers
- Refunds only the target task amount, rather than the entire contract balance

### Reputation

- Records task completions and ratings
- Exposes score and average-rating reads
- Restricts reputation mutation to the administrator

## 13. Demo Mode

Demo Mode is the supported hackathon path. It seeds CodingAgent, SecurityAgent, TestingAgent, ResearchAgent, DeploymentAgent, and DatabaseAgent, along with policies and realistic marketplace data.

It works without an RPC endpoint, testnet funds, wallet extension, or LLM key. Simulated hashes use the `demo_tx_` prefix and the UI consistently shows **Demo Mode** or **Demo Transaction**.

## 14. Local setup

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

The demo API is available at `http://localhost:8000`. Interactive API documentation is at `/docs`.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

### Contracts

```powershell
cd contracts
npm install
npm run compile
npm test
npm run node
# In a second terminal:
npm run deploy
```

## 15. Hackathon demo script

1. Open `/` and state the core idea: **AI provides intelligence. Blockchain provides trust.**
2. Open `/agents`, filter for security, and select SecurityAgent.
3. Show its verification, capability, reputation, wallet, and permission-policy data.
4. Open `/console` and run: `Build a REST API and make sure it is secure.`
5. Narrate only the operational events: analysis, verified discovery, deterministic permission check, demo escrow, execution, settlement, and reputation update.
6. Open `/transactions` to show the lifecycle and simulated hashes.
7. Open `/reputation` to show the new audit event.
8. Return to `/console` and select **Test $3 budget limit**. Explain that the system rejects the request before escrow because policy enforcement is deterministic.

## 16. Test results

At the latest verification:

- Frontend ESLint: passed
- Frontend production build: passed
- Backend integration suite: 3 passing tests
- Solidity / Hardhat suite: 15 passing tests

Backend coverage includes seeded marketplace discovery, the full orchestration-to-settlement lifecycle, recorded operational events, stored structured results, and the transaction-limit failure path. Contract coverage includes registration, permissions, escrow release/refund, reputation, administrator access controls, and refund isolation.

## 17. Security posture and limitations

Implemented safeguards:

- AI orchestration cannot directly execute blockchain actions.
- Permission and budget checks occur before escrow creation.
- Agent registration and availability are validated before selection.
- Contract administrative write paths are access-controlled.
- Escrow uses state changes before transfer and refunds the individual task amount.
- Demo transactions are explicitly labeled simulated.

Current prototype limitations:

- No MetaMask/wallet-signing interface yet.
- `BlockchainService` is a Demo Mode abstraction; production needs real Web3 transaction adapters, deployed addresses, signing, receipt verification, and error recovery.
- No application authentication or ownership authorization for public API writes; production should add authenticated owner sessions and server-side authorization.
- Deterministic keyword capability analysis is used instead of a live LLM structured-output integration.
- Daily spending is calculated from recorded demo escrow deposits; production needs time-windowed accounting and chain reconciliation.
- Dispute, timeout, and rating workflows are modeled only at a basic prototype level.

## 18. Deployment direction

For a production deployment:

1. Deploy contracts to the selected network and verify their source.
2. Use a managed PostgreSQL database and migrations.
3. Add authenticated user and wallet ownership verification.
4. Replace simulated `BlockchainService` behavior with signed RPC calls and receipt polling.
5. Configure restrictive CORS origins, secret management, rate limits, logging, and monitoring.
6. Deploy the Next.js frontend and FastAPI API independently.
7. Run security review, full lifecycle tests, and testnet acceptance tests before handling real funds.
