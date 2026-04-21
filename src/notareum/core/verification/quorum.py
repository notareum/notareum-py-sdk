"""Quorum calculation logic matching NotareumVerificationEngine exactly.

Resolution logic:
    1. Wait until total attestations >= quorum_size.
    2. Compute (approvals * BPS_DENOM) // total >= threshold.
    3. If true: VERIFIED. Else: UNVERIFIED.
"""

from __future__ import annotations

from ..constants import BPS_DENOM
from ..errors import QuorumError
from ..nota.types import VerificationLevel
from .types import QUORUM_CONFIGS, QuorumConfig

__all__ = [
    "QuorumConfig",
    "get_quorum_config",
    "is_quorum_reached",
    "min_approvals_to_pass",
    "resolve_quorum",
]


def get_quorum_config(level: VerificationLevel | int) -> QuorumConfig:
    """Return the quorum configuration for a given verification level."""
    key = VerificationLevel(level) if not isinstance(level, VerificationLevel) else level
    config = QUORUM_CONFIGS.get(key)
    if config is None:
        raise QuorumError(f"Unknown verification level: {level}")
    return config


def is_quorum_reached(
    level: VerificationLevel | int,
    approvals: int,
    rejections: int,
) -> bool:
    """Return True if total attestations meet or exceed the quorum size."""
    config = get_quorum_config(level)
    return approvals + rejections >= config.quorum_size


def resolve_quorum(
    level: VerificationLevel | int,
    approvals: int,
    rejections: int,
) -> bool:
    """Determine the outcome once quorum is reached.

    Matches the contract logic: ``(approvals * BPS_DENOM) / total >= threshold``.

    Returns:
        True = VERIFIED, False = UNVERIFIED (rejected).

    Raises:
        QuorumError: If quorum has not been reached yet.
    """
    config = get_quorum_config(level)
    total = approvals + rejections
    if total < config.quorum_size:
        raise QuorumError(
            f"Quorum not reached: need {config.quorum_size} attestations, got {total}."
        )
    return (approvals * BPS_DENOM) // total >= config.threshold_bps


def min_approvals_to_pass(level: VerificationLevel | int) -> int:
    """Return the minimum number of approvals needed to pass at a given quorum size.

    Useful for UI and off-chain tooling.
    """
    config = get_quorum_config(level)
    for approvals in range(config.quorum_size + 1):
        if (approvals * BPS_DENOM) // config.quorum_size >= config.threshold_bps:
            return approvals
    return config.quorum_size
