"""Simple blockchain abstraction with demo-mode simulation.

Provides `BlockchainService` which centralizes on-chain interactions.
In demo mode the service returns simulated transaction hashes and confirmations.
"""
from __future__ import annotations

import uuid
from typing import Dict, Any

from app.config import settings


class BlockchainService:
    def __init__(self):
        self.demo = bool(getattr(settings, "demo_mode", False))

    def _fake_tx(self, prefix: str) -> Dict[str, Any]:
        tx_hash = f"demo_tx_{prefix}_{uuid.uuid4().hex[:12]}"
        return {"tx_hash": tx_hash, "status": "confirmed" if self.demo else "pending"}

    def register_agent(self, wallet: str, owner: str, name: str, metadata_uri: str | None = None) -> Dict[str, Any]:
        """Register an agent on chain. Returns a dict with `tx_hash` and `status`.
        In demo mode this is simulated.
        """
        if self.demo:
            return self._fake_tx("register")

        # TODO: implement real chain integration (web3/ethers) in production
        return self._fake_tx("register")

    def check_agent(self, wallet: str) -> Dict[str, Any]:
        if self.demo:
            # Simulate agent exists if wallet ends with even hex char
            exists = wallet and wallet[-1] in "02468aceACE"
            return {"exists": exists, "is_verified": exists}
        return {"exists": False, "is_verified": False}

    def create_escrow(self, from_address: str, to_address: str, amount: float) -> Dict[str, Any]:
        return self._fake_tx("escrow")

    def release_payment(self, escrow_tx: str) -> Dict[str, Any]:
        return self._fake_tx("release")

    def refund_escrow(self, escrow_tx: str) -> Dict[str, Any]:
        return self._fake_tx("refund")

    def update_reputation(self, agent_wallet: str, delta: float) -> Dict[str, Any]:
        return self._fake_tx("reputation")


blockchain = BlockchainService()
