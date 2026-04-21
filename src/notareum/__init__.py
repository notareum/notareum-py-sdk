"""Notareum Python SDK: unified entry point.

Example::

    from notareum import Notareum
    from web3 import Web3
    from eth_account import Account

    w3 = Web3(Web3.HTTPProvider("https://mainnet.example"))
    acct = Account.from_key("0x...")
    ntm = Notareum(
        provider=w3,
        contracts={
            "nota_token": "0x...",
            "ve_nota": "0x...",
            "validator_staking": "0x...",
            "nota_registry": "0x...",
            "verification_engine": "0x...",
            "slashing_manager": "0x...",
            "fee_manager": "0x...",
            "access_manager": "0x...",
        },
        account=acct,
    )
    nota = ntm.nota.create(type="address", chain_id=1, chain_name="ethereum", identifier="0x...")
    signed = nota.sign("0x...private...")
    print(signed.serialize())
"""

from __future__ import annotations

from typing import Any

from .clients import (
    FeeClient,
    GovernanceClient,
    NotaFileClient,
    RegistryClient,
    StakingClient,
    VerificationClient,
)
from .core.errors import ConfigurationError
from .types import ContractAddresses

__version__ = "0.1.0"


class Notareum:
    """Unified Notareum SDK instance.

    Attributes:
        nota: :class:`NotaFileClient` for .nota file operations.
        registry: :class:`RegistryClient` for the on-chain registry.
        verification: :class:`VerificationClient` for verification requests.
        staking: :class:`StakingClient` for validator staking.
        governance: :class:`GovernanceClient` for veNOTA governance.
        fee: :class:`FeeClient` for protocol fee queries and updates.
    """

    def __init__(
        self,
        *,
        provider: Any,
        contracts: ContractAddresses | dict[str, str],
        account: Any | None = None,
    ) -> None:
        """Create a Notareum SDK instance.

        Args:
            provider: A ``web3.Web3`` instance.
            contracts: Mapping of contract names to deployed addresses.
                Expected keys: ``nota_token``, ``ve_nota``,
                ``validator_staking``, ``nota_registry``,
                ``verification_engine``, ``slashing_manager``,
                ``fee_manager``, ``access_manager``.
            account: Optional ``eth_account.Account`` used for write operations.
        """
        if provider is None:
            raise ConfigurationError("provider is required")
        if not isinstance(contracts, dict):
            raise ConfigurationError("contracts must be a mapping of name to address")

        self._provider = provider
        self._contracts = dict(contracts)
        self._account = account

        def _addr(key: str) -> str:
            val = self._contracts.get(key)
            if not val:
                raise ConfigurationError(f"missing contract address: {key}")
            return val

        self.nota = NotaFileClient()
        self.registry = RegistryClient(_addr("nota_registry"), provider, account)
        self.verification = VerificationClient(_addr("verification_engine"), provider, account)
        self.staking = StakingClient(_addr("validator_staking"), provider, account)
        self.governance = GovernanceClient(_addr("ve_nota"), provider, account)
        self.fee = FeeClient(_addr("fee_manager"), provider, account)

    @property
    def provider(self) -> Any:
        """The configured Web3 provider."""
        return self._provider

    @property
    def account(self) -> Any | None:
        """The configured eth_account, or None for read-only mode."""
        return self._account


__all__ = ["Notareum", "__version__"]
