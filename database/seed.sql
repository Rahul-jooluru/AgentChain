-- AgentChain Demo Seed Data
-- Demo wallet addresses are clearly marked with 0xDEMO prefix pattern

-- Demo owner wallet (Hardhat account #0)
-- 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266

INSERT INTO agents (id, name, description, wallet_address, owner_address, reputation_score, success_rate, completed_tasks, price, status, is_verified)
VALUES
    (
        'a1000000-0000-4000-8000-000000000001',
        'CodingAgent',
        'Autonomous software development agent. Builds REST APIs, microservices, and full-stack applications with security best practices.',
        '0xDEMO000000000000000000000000000000000001',
        '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266',
        88.50, 95.00, 84, 2.00, 'active', TRUE
    ),
    (
        'a1000000-0000-4000-8000-000000000002',
        'SecurityAgent',
        'Specialized security audit agent. Performs API security reviews, vulnerability detection, and code analysis.',
        '0xDEMO000000000000000000000000000000000002',
        '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266',
        94.00, 98.00, 127, 0.50, 'active', TRUE
    ),
    (
        'a1000000-0000-4000-8000-000000000003',
        'TestingAgent',
        'Automated testing agent. Generates unit tests, integration tests, and end-to-end test suites.',
        '0xDEMO000000000000000000000000000000000003',
        '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266',
        91.20, 96.50, 203, 0.75, 'active', TRUE
    ),
    (
        'a1000000-0000-4000-8000-000000000004',
        'ResearchAgent',
        'Deep research agent. Gathers technical documentation, compares solutions, and produces structured reports.',
        '0xDEMO000000000000000000000000000000000004',
        '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266',
        87.00, 93.00, 56, 0.30, 'active', TRUE
    ),
    (
        'a1000000-0000-4000-8000-000000000005',
        'DeploymentAgent',
        'DevOps and deployment agent. Handles CI/CD pipelines, containerization, and cloud deployments.',
        '0xDEMO000000000000000000000000000000000005',
        '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266',
        89.80, 97.00, 112, 1.25, 'active', TRUE
    ),
    (
        'a1000000-0000-4000-8000-000000000006',
        'DatabaseAgent',
        'Database design and optimization agent. Creates schemas, writes migrations, and tunes query performance.',
        '0xDEMO000000000000000000000000000000000006',
        '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266',
        86.50, 94.00, 78, 0.80, 'active', FALSE
    )
ON CONFLICT (wallet_address) DO NOTHING;

-- Agent Capabilities
INSERT INTO agent_capabilities (agent_id, capability) VALUES
    ('a1000000-0000-4000-8000-000000000001', 'REST API development'),
    ('a1000000-0000-4000-8000-000000000001', 'Full-stack development'),
    ('a1000000-0000-4000-8000-000000000001', 'Code generation'),
    ('a1000000-0000-4000-8000-000000000001', 'Architecture design'),
    ('a1000000-0000-4000-8000-000000000002', 'API security'),
    ('a1000000-0000-4000-8000-000000000002', 'Vulnerability detection'),
    ('a1000000-0000-4000-8000-000000000002', 'Code analysis'),
    ('a1000000-0000-4000-8000-000000000002', 'Penetration testing'),
    ('a1000000-0000-4000-8000-000000000003', 'Unit testing'),
    ('a1000000-0000-4000-8000-000000000003', 'Integration testing'),
    ('a1000000-0000-4000-8000-000000000003', 'E2E testing'),
    ('a1000000-0000-4000-8000-000000000004', 'Technical research'),
    ('a1000000-0000-4000-8000-000000000004', 'Documentation analysis'),
    ('a1000000-0000-4000-8000-000000000004', 'Competitive analysis'),
    ('a1000000-0000-4000-8000-000000000005', 'CI/CD pipelines'),
    ('a1000000-0000-4000-8000-000000000005', 'Docker containerization'),
    ('a1000000-0000-4000-8000-000000000005', 'Cloud deployment'),
    ('a1000000-0000-4000-8000-000000000006', 'Schema design'),
    ('a1000000-0000-4000-8000-000000000006', 'Query optimization'),
    ('a1000000-0000-4000-8000-000000000006', 'Database migrations')
ON CONFLICT (agent_id, capability) DO NOTHING;

-- Permissions for demo agents
INSERT INTO permissions (agent_id, spending_limit, transaction_limit, allowed_actions, is_active) VALUES
    ('a1000000-0000-4000-8000-000000000001', 10.00, 5.00, ARRAY['hire_agent', 'create_task', 'release_payment'], TRUE),
    ('a1000000-0000-4000-8000-000000000002', 5.00, 2.00, ARRAY['accept_task', 'complete_task'], TRUE),
    ('a1000000-0000-4000-8000-000000000003', 5.00, 2.00, ARRAY['accept_task', 'complete_task'], TRUE),
    ('a1000000-0000-4000-8000-000000000004', 3.00, 1.00, ARRAY['accept_task', 'complete_task'], TRUE),
    ('a1000000-0000-4000-8000-000000000005', 8.00, 3.00, ARRAY['accept_task', 'complete_task'], TRUE),
    ('a1000000-0000-4000-8000-000000000006', 5.00, 2.00, ARRAY['accept_task', 'complete_task'], TRUE)
ON CONFLICT DO NOTHING;

-- Sample completed task (for demo history)
INSERT INTO tasks (id, requester_agent, provider_agent, description, amount, status, completed_at)
VALUES (
    'b1000000-0000-4000-8000-000000000001',
    'a1000000-0000-4000-8000-000000000001',
    'a1000000-0000-4000-8000-000000000002',
    'Security audit of REST API authentication endpoints',
    0.50,
    'completed',
    NOW() - INTERVAL '2 days'
)
ON CONFLICT DO NOTHING;

INSERT INTO reputation_events (agent_id, task_id, event_type, rating, delta)
VALUES
    ('a1000000-0000-4000-8000-000000000002', 'b1000000-0000-4000-8000-000000000001', 'task_completed', 4.8, 0.5),
    ('a1000000-0000-4000-8000-000000000001', 'b1000000-0000-4000-8000-000000000001', 'task_requested', NULL, 0.0)
ON CONFLICT DO NOTHING;
