"""Types and constants for the .nota file format.

Based on the Notareum Protocol whitepaper Section 2 and the
NotareumNotaRegistry contract enums.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any, Literal


# ---------------------------------------------------------------------------
# Enums (matching contract values exactly)
# ---------------------------------------------------------------------------


class ResourceType:
    """Well-known resource type constants.

    Integer values match the uint8 constants in NotareumNotaRegistry.
    New types may be added via governance without redeploying contracts.
    """

    ADDRESS: int = 0
    TRANSACTION: int = 1
    CONTRACT: int = 2
    IPFS: int = 3
    NFT: int = 4
    METADATA: int = 5


ResourceTypeId = int
ResourceTypeString = str

WELL_KNOWN_TYPE_STRINGS: tuple[str, ...] = (
    "address",
    "transaction",
    "contract",
    "ipfs",
    "nft",
    "metadata",
)


_type_string_to_id: dict[str, int] = {
    "address": ResourceType.ADDRESS,
    "transaction": ResourceType.TRANSACTION,
    "contract": ResourceType.CONTRACT,
    "ipfs": ResourceType.IPFS,
    "nft": ResourceType.NFT,
    "metadata": ResourceType.METADATA,
}

_type_id_to_string: dict[int, str] = {
    ResourceType.ADDRESS: "address",
    ResourceType.TRANSACTION: "transaction",
    ResourceType.CONTRACT: "contract",
    ResourceType.IPFS: "ipfs",
    ResourceType.NFT: "nft",
    ResourceType.METADATA: "metadata",
}


def register_resource_type(type_id: int, type_string: str) -> None:
    """Register a custom resource type (for governance-added types)."""
    _type_string_to_id[type_string] = type_id
    _type_id_to_string[type_id] = type_string


def resolve_resource_type_id(type_string: str) -> int | None:
    """Resolve a .nota type string to a uint8 type ID."""
    return _type_string_to_id.get(type_string)


def resolve_resource_type_string(type_id: int) -> str | None:
    """Resolve a uint8 type ID to a .nota type string."""
    return _type_id_to_string.get(type_id)


def is_valid_resource_type(type_string: str) -> bool:
    """Return True if the type string is known."""
    return type_string in _type_string_to_id


def is_valid_resource_type_id(type_id: int) -> bool:
    """Return True if the type ID is known."""
    return type_id in _type_id_to_string


class VerificationStatus(IntEnum):
    """Matches NotareumNotaRegistry.VerificationStatus."""

    UNVERIFIED = 0
    PENDING = 1
    VERIFIED = 2
    DISPUTED = 3
    REVOKED = 4


VerificationStatusString = Literal[
    "unverified",
    "pending",
    "verified",
    "disputed",
    "revoked",
]


class VerificationLevel(IntEnum):
    """Matches NotareumNotaRegistry.VerificationLevel."""

    BASIC = 0
    ENHANCED = 1
    INSTITUTIONAL = 2


VerificationLevelString = Literal["basic", "enhanced", "institutional"]


# ---------------------------------------------------------------------------
# .nota file structures (dict-shaped for JSON parity with TS)
# ---------------------------------------------------------------------------


@dataclass
class NotaChain:
    """The `chain` section of a .nota file."""

    name: str
    chain_id: int
    network: str | None = None


@dataclass
class NotaResource:
    """The `resource` section of a .nota file."""

    identifier: str
    name: str | None = None
    alias: str | None = None
    description: str | None = None
    metadata: dict[str, Any] | None = None


@dataclass
class NotaVerification:
    """The `verification` section of a .nota file."""

    status: str
    level: str | None = None
    validators: list[str] | None = None
    proof_hash: str | None = None


@dataclass
class NotaSignature:
    """The `signature` section of a .nota file."""

    algorithm: str
    curve: str
    address: str
    message: str
    signature: str
    timestamp: int


@dataclass
class NotaIssuer:
    """The `issuer` section of a .nota file."""

    address: str
    name: str | None = None
    verified: bool | None = None
    entity_type: str | None = None


@dataclass
class NotaMetadata:
    """Metadata for building a .nota file."""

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


# NotaFile is represented as a plain dict (JSON shape) for direct interop with
# the TypeScript SDK and on-disk files. Helpers read/write dicts directly.
NotaFile = dict
