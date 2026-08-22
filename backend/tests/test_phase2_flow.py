"""Integration coverage for the deterministic Phase 2 demo path."""

import unittest

from fastapi.testclient import TestClient

from app.main import app


class Phase2FlowTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)

    def test_marketplace_exposes_seeded_verified_security_agent(self):
        response = self.client.get("/api/agents", params={"capability": "security", "min_reputation": 90})
        self.assertEqual(response.status_code, 200)
        agents = response.json()["agents"]
        self.assertTrue(any(agent["name"] == "SecurityAgent" and agent["is_verified"] for agent in agents))

    def test_orchestration_funds_executes_and_records_audit_events(self):
        response = self.client.post("/api/ai/orchestrate", json={"prompt": "Build a REST API and make sure it is secure.", "max_budget": 2})
        self.assertEqual(response.status_code, 200)
        task_id = response.json()["task_id"]

        execution = self.client.post(f"/api/tasks/{task_id}/execute")
        self.assertEqual(execution.status_code, 200)
        self.assertEqual(execution.json()["status"], "COMPLETED")

        events = self.client.get(f"/api/tasks/{task_id}/events").json()
        event_types = [event["event_type"] for event in events]
        self.assertEqual(event_types, ["REQUESTED", "AUTHORIZED", "ESCROW_FUNDED", "IN_PROGRESS", "COMPLETED", "PAYMENT_RELEASED"])
        self.assertIn("result", events[4]["payload"])

    def test_transaction_limit_blocks_escrow_before_it_is_created(self):
        response = self.client.post("/api/ai/orchestrate", json={"prompt": "Build a REST API and make sure it is secure.", "max_budget": 3})
        self.assertEqual(response.status_code, 400)
        self.assertIn("transaction limit", response.json()["detail"]["reason"])


if __name__ == "__main__":
    unittest.main()
