"""Verification types matching NotareumVerificationEngine constants exactly.

Contract source: NotareumVerificationEngine.sol.

    QUORUM_BASIC = 3, QUORUM_ENHANCED = 7, QUORUM_INSTITUTIONAL = 15
    THRESHOLD_BASIC = 6700, THRESHOLD_ENHANCED = 7500, THRESHOLD_INSTITUTIONAL = 7500
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

from ..nota.types import VerificationLevel

__all__ = [
    "AttestationResult",
    "QuorumConfig",
    "QUORUM_CONFIGS",
    "VerificationLevel",
]


class AttestationResult(IntEnum):
    """Attestation result (mirrors the boolean in the contract)."""

    REJECT = 0
    APPROVE = 1


@dataclass(frozen=True)
class QuorumConfig:
    """Quorum configuration for a verification level."""

    quorum_size: int
    threshold_bps: int


QUORUM_CONFIGS: dict[VerificationLevel, QuorumConfig] = {
    VerificationLevel.BASIC: QuorumConfig(quorum_size=3, threshold_bps=6700),
    VerificationLevel.ENHANCED: QuorumConfig(quorum_size=7, threshold_bps=7500),
    VerificationLevel.INSTITUTIONAL: QuorumConfig(quorum_size=15, threshold_bps=7500),
}
