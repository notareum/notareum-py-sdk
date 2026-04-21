"""GovernanceClient: wraps the NotareumVeNOTA contract."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..abi import NOTAREUM_VE_NOTA_ABI
from ..core.errors import ContractCallError
from ._base import BaseClient


@dataclass
class VeNOTALock:
    """A veNOTA lock record."""

    lock_id: int
    amount: int
    unlock_time: int
    voting_power: int


class GovernanceClient(BaseClient):
    """Client for the on-chain NotareumVeNOTA contract."""

    def __init__(self, address: str, provider: Any, account: Any | None = None) -> None:
        super().__init__(address, provider, NOTAREUM_VE_NOTA_ABI, account)

    def lock(self, amount: int, duration: int) -> str:
        """Lock NOTA tokens to receive veNOTA voting power."""
        self._require_account("lock")
        fn = self._contract.functions.lock(int(amount), int(duration))
        return self._send_tx(fn, "lock")

    def extend_lock(self, lock_id: int, additional_duration: int) -> str:
        """Extend an existing lock duration."""
        self._require_account("extend_lock")
        fn = self._contract.functions.extendLock(int(lock_id), int(additional_duration))
        return self._send_tx(fn, "extendLock")

    def unlock(self, lock_id: int) -> str:
        """Unlock and withdraw NOTA after the lock has expired."""
        self._require_account("unlock")
        fn = self._contract.functions.unlock(int(lock_id))
        return self._send_tx(fn, "unlock")

    def get_voting_power(self, address: str) -> int:
        """Return the total voting power (veNOTA balance) for an address."""
        try:
            return int(
                self._contract.functions.votingPower(
                    self._provider.to_checksum_address(address)
                ).call()
            )
        except Exception as err:
            raise ContractCallError("votingPower", err) from err

    def get_lock(self, lock_id: int) -> VeNOTALock:
        """Get a specific lock record. Matches ``getLock(uint256 lockId)``."""
        try:
            l = self._contract.functions.getLock(int(lock_id)).call()
        except Exception as err:
            raise ContractCallError("getLock", err) from err
        return VeNOTALock(
            lock_id=int(lock_id),
            amount=int(l[0]),
            unlock_time=int(l[1]),
            voting_power=int(l[2]),
        )

    def get_total_supply(self) -> int:
        """Return the total veNOTA supply."""
        try:
            return int(self._contract.functions.totalSupply().call())
        except Exception as err:
            raise ContractCallError("totalSupply", err) from err
