"""SDK-specific types for the Notareum Python SDK."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, TypedDict


class ContractAddresses(TypedDict, total=False):
    """Deployed contract addresses for the Notareum Protocol.

    All keys are optional at the TypedDict level so partial configurations
    are allowed, but the ``Notareum`` constructor will raise a
    ``ConfigurationError`` if a required address is missing for a client
    that is actually used.
    """

    access_manager: str
    nota_token: str
    ve_nota: str
    validator_staking: str
    nota_registry: str
    verification_engine: str
    slashing_manager: str
    fee_manager: str


@dataclass
class NotareumConfig:
    """Configuration for a Notareum SDK instance."""

    provider: Any
    contracts: ContractAddresses
    account: Any | None = None


@dataclass
class CreateNotaOptions:
    """Options for creating a .nota file."""

    type: str
    chain_name: str
    chain_id: int
    identifier: str
    network: str | None = None
    name: str | None = None
    alias: str | None = None
    description: str | None = None
    resource_metadata: dict[str, Any] | None = None
    issuer_name: str | None = None
    issuer_entity_type: str | None = None
