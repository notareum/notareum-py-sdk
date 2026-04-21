"""Staking types matching NotareumValidatorStaking enums and constants exactly.

Contract source: NotareumValidatorStaking.sol.

    enum Tier { NONE, BASIC, PROFESSIONAL, ENTERPRISE, INSTITUTIONAL }
    BASIC_MIN = 10_000 * 10^18
    PROFESSIONAL_MIN = 50_000 * 10^18
    ENTERPRISE_MIN = 250_000 * 10^18
    INSTITUTIONAL_MIN = 1_000_000 * 10^18
    BASIC_DAILY_LIMIT = 100
    PROFESSIONAL_DAILY_LIMIT = 500
    ENTERPRISE_DAILY_LIMIT = 2500
    INSTITUTIONAL_DAILY_LIMIT = type(uint256).max (unlimited)
    UNBONDING_PERIOD_SECONDS = 14 days
"""

from __future__ import annotations

from enum import IntEnum

from ..constants import (
    BASIC_DAILY_LIMIT,
    BASIC_MIN,
    BASIC_REWARD_MUL,
    BASIC_SLASH_BPS,
    ENTERPRISE_DAILY_LIMIT,
    ENTERPRISE_MIN,
    ENTERPRISE_REWARD_MUL,
    ENTERPRISE_SLASH_BPS,
    INSTITUTIONAL_MIN,
    INSTITUTIONAL_REWARD_MUL,
    INSTITUTIONAL_SLASH_BPS,
    PROFESSIONAL_DAILY_LIMIT,
    PROFESSIONAL_MIN,
    PROFESSIONAL_REWARD_MUL,
    PROFESSIONAL_SLASH_BPS,
    UNBONDING_PERIOD_SECONDS,
)

__all__ = [
    "StakingTier",
    "TIER_DAILY_LIMITS",
    "TIER_MINIMUMS",
    "TIER_REWARD_MULTIPLIERS",
    "TIER_SLASH_BPS",
    "UNBONDING_PERIOD",
    "compute_staking_tier",
]


class StakingTier(IntEnum):
    """Staking tier enum. Matches NotareumValidatorStaking.Tier.

    NONE = 0 means below minimum stake (not an active validator).
    """

    NONE = 0
    BASIC = 1
    PROFESSIONAL = 2
    ENTERPRISE = 3
    INSTITUTIONAL = 4


TIER_MINIMUMS: dict[StakingTier, int | None] = {
    StakingTier.NONE: None,
    StakingTier.BASIC: BASIC_MIN,
    StakingTier.PROFESSIONAL: PROFESSIONAL_MIN,
    StakingTier.ENTERPRISE: ENTERPRISE_MIN,
    StakingTier.INSTITUTIONAL: INSTITUTIONAL_MIN,
}


TIER_DAILY_LIMITS: dict[StakingTier, int | None] = {
    StakingTier.NONE: 0,
    StakingTier.BASIC: BASIC_DAILY_LIMIT,
    StakingTier.PROFESSIONAL: PROFESSIONAL_DAILY_LIMIT,
    StakingTier.ENTERPRISE: ENTERPRISE_DAILY_LIMIT,
    StakingTier.INSTITUTIONAL: None,  # unlimited
}


TIER_SLASH_BPS: dict[StakingTier, int] = {
    StakingTier.NONE: 0,
    StakingTier.BASIC: BASIC_SLASH_BPS,
    StakingTier.PROFESSIONAL: PROFESSIONAL_SLASH_BPS,
    StakingTier.ENTERPRISE: ENTERPRISE_SLASH_BPS,
    StakingTier.INSTITUTIONAL: INSTITUTIONAL_SLASH_BPS,
}


TIER_REWARD_MULTIPLIERS: dict[StakingTier, int] = {
    StakingTier.NONE: 0,
    StakingTier.BASIC: BASIC_REWARD_MUL,
    StakingTier.PROFESSIONAL: PROFESSIONAL_REWARD_MUL,
    StakingTier.ENTERPRISE: ENTERPRISE_REWARD_MUL,
    StakingTier.INSTITUTIONAL: INSTITUTIONAL_REWARD_MUL,
}


UNBONDING_PERIOD: int = UNBONDING_PERIOD_SECONDS


def compute_staking_tier(staked_amount: int) -> StakingTier:
    """Compute the staking tier for a given staked amount.

    Matches the contract's ``_computeTier`` logic exactly.

    Args:
        staked_amount: Total staked NOTA in wei (18 decimals).

    Returns:
        The corresponding StakingTier.
    """
    if staked_amount >= INSTITUTIONAL_MIN:
        return StakingTier.INSTITUTIONAL
    if staked_amount >= ENTERPRISE_MIN:
        return StakingTier.ENTERPRISE
    if staked_amount >= PROFESSIONAL_MIN:
        return StakingTier.PROFESSIONAL
    if staked_amount >= BASIC_MIN:
        return StakingTier.BASIC
    return StakingTier.NONE
