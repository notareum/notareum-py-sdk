"""Shared base for on-chain clients."""

from __future__ import annotations

from typing import Any

from ..core.errors import ContractCallError, SignerRequiredError


class BaseClient:
    """Common helpers for Web3 contract clients."""

    def __init__(
        self,
        address: str,
        provider: Any,
        abi: list[dict[str, Any]],
        account: Any | None = None,
    ) -> None:
        self._provider = provider
        self._account = account
        self._address = address
        self._contract = provider.eth.contract(
            address=provider.to_checksum_address(address),
            abi=abi,
        )

    @property
    def address(self) -> str:
        """The on-chain address of the wrapped contract."""
        return self._address

    @property
    def contract(self) -> Any:
        """The raw web3.py Contract instance."""
        return self._contract

    def _require_account(self, method: str) -> Any:
        if self._account is None:
            raise SignerRequiredError(method)
        return self._account

    def _send_tx(self, fn: Any, method: str) -> str:
        """Build, sign, and send a transaction from the configured account.

        Returns:
            The transaction hash as a 0x-prefixed hex string.
        """
        acct = self._require_account(method)
        try:
            tx = fn.build_transaction(
                {
                    "from": acct.address,
                    "nonce": self._provider.eth.get_transaction_count(acct.address),
                }
            )
            signed = acct.sign_transaction(tx)
            raw = getattr(signed, "rawTransaction", None) or getattr(
                signed, "raw_transaction", None
            )
            tx_hash = self._provider.eth.send_raw_transaction(raw)
            return tx_hash.hex() if isinstance(tx_hash, (bytes, bytearray)) else str(tx_hash)
        except Exception as err:
            raise ContractCallError(method, err) from err

    def _call(self, fn: Any, method: str) -> Any:
        """Execute a read-only call."""
        try:
            return fn.call()
        except Exception as err:
            raise ContractCallError(method, err) from err
