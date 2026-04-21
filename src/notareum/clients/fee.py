"""FeeClient: wraps the NotareumFeeManager contract."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..abi import NOTAREUM_FEE_MANAGER_ABI
from ..core.errors import ContractCallError
from ._base import BaseClient


@dataclass
class FeeConfig:
    """Fee configuration from the protocol."""

    verification_fee: int
    alias_fee: int
    dispute_bond: int
    fee_collector: str


class FeeClient(BaseClient):
    """Client for the on-chain NotareumFeeManager contract."""

    def __init__(self, address: str, provider: Any, account: Any | None = None) -> None:
        super().__init__(address, provider, NOTAREUM_FEE_MANAGER_ABI, account)

    def get_verification_fee(self, level: int) -> int:
        """Get the current verification fee for a given level."""
        try:
            return int(
                self._contract.functions.getVerificationFee(int(level)).call()
            )
        except Exception as err:
            raise ContractCallError("getVerificationFee", err) from err

    def get_alias_fee(self) -> int:
        """Get the alias registration fee."""
        try:
            return int(self._contract.functions.aliasFee().call())
        except Exception as err:
            raise ContractCallError("aliasFee", err) from err

    def get_dispute_bond(self) -> int:
        """Get the dispute bond amount."""
        try:
            return int(self._contract.functions.disputeBond().call())
        except Exception as err:
            raise ContractCallError("disputeBond", err) from err

    def get_fee_collector(self) -> str:
        """Get the fee collector address."""
        try:
            return str(self._contract.functions.feeCollector().call())
        except Exception as err:
            raise ContractCallError("feeCollector", err) from err

    def get_fee_config(self) -> FeeConfig:
        """Collect all fee config in sequence."""
        return FeeConfig(
            verification_fee=self.get_verification_fee(0),
            alias_fee=self.get_alias_fee(),
            dispute_bond=self.get_dispute_bond(),
            fee_collector=self.get_fee_collector(),
        )

    def set_verification_fee(self, level: int, fee: int) -> str:
        """Update the verification fee (governance)."""
        self._require_account("set_verification_fee")
        fn = self._contract.functions.setVerificationFee(int(level), int(fee))
        return self._send_tx(fn, "setVerificationFee")

    def set_alias_fee(self, fee: int) -> str:
        """Update the alias fee (governance)."""
        self._require_account("set_alias_fee")
        fn = self._contract.functions.setAliasFee(int(fee))
        return self._send_tx(fn, "setAliasFee")
