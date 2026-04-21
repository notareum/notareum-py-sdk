"""Registry types matching NotareumNotaRegistry constants.

Contract source: NotareumNotaRegistry.sol.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..nota.types import ResourceType, VerificationStatus

__all__ = [
    "ResourceInfo",
    "ResourceType",
    "VerificationStatus",
]


@dataclass
class ResourceInfo:
    """On-chain resource record as returned by ``NotareumNotaRegistry.getResource``."""

    resource_id: str
    owner: str
    resource_type: int
    chain_id: int
    identifier: str
    alias: str
    verification_status: int
    registered_at: int
    proof_hash: str
