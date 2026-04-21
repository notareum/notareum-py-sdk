"""Tests for staking helpers."""

from __future__ import annotations

from notareum.core.constants import (
    BASIC_MIN,
    ENTERPRISE_MIN,
    INSTITUTIONAL_MIN,
    PROFESSIONAL_MIN,
)
from notareum.core.staking import (
    StakingTier,
    TIER_DAILY_LIMITS,
    TIER_MINIMUMS,
    TIER_REWARD_MULTIPLIERS,
    TIER_SLASH_BPS,
    UNBONDING_PERIOD,
    compute_staking_tier,
)


def test_tier_enum_values() -> None:
    assert StakingTier.NONE == 0
    assert StakingTier.BASIC == 1
    assert StakingTier.PROFESSIONAL == 2
    assert StakingTier.ENTERPRISE == 3
    assert StakingTier.INSTITUTIONAL == 4


def test_tier_minimums_mapping() -> None:
    assert TIER_MINIMUMS[StakingTier.NONE] is None
    assert TIER_MINIMUMS[StakingTier.BASIC] == BASIC_MIN
    assert TIER_MINIMUMS[StakingTier.PROFESSIONAL] == PROFESSIONAL_MIN
    assert TIER_MINIMUMS[StakingTier.ENTERPRISE] == ENTERPRISE_MIN
    assert TIER_MINIMUMS[StakingTier.INSTITUTIONAL] == INSTITUTIONAL_MIN


def test_daily_limits_mapping() -> None:
    assert TIER_DAILY_LIMITS[StakingTier.NONE] == 0
    assert TIER_DAILY_LIMITS[StakingTier.BASIC] == 100
    assert TIER_DAILY_LIMITS[StakingTier.PROFESSIONAL] == 500
    assert TIER_DAILY_LIMITS[StakingTier.ENTERPRISE] == 2500
    assert TIER_DAILY_LIMITS[StakingTier.INSTITUTIONAL] is None


def test_slash_bps_mapping() -> None:
    assert TIER_SLASH_BPS[StakingTier.NONE] == 0
    assert TIER_SLASH_BPS[StakingTier.BASIC] == 2500
    assert TIER_SLASH_BPS[StakingTier.PROFESSIONAL] == 3500
    assert TIER_SLASH_BPS[StakingTier.ENTERPRISE] == 5000
    assert TIER_SLASH_BPS[StakingTier.INSTITUTIONAL] == 7500


def test_reward_multipliers_mapping() -> None:
    assert TIER_REWARD_MULTIPLIERS[StakingTier.BASIC] == 1000
    assert TIER_REWARD_MULTIPLIERS[StakingTier.PROFESSIONAL] == 1500
    assert TIER_REWARD_MULTIPLIERS[StakingTier.ENTERPRISE] == 2500
    assert TIER_REWARD_MULTIPLIERS[StakingTier.INSTITUTIONAL] == 4000


def test_unbonding_period_is_14_days() -> None:
    assert UNBONDING_PERIOD == 14 * 24 * 60 * 60


def test_compute_tier_below_basic() -> None:
    assert compute_staking_tier(0) == StakingTier.NONE
    assert compute_staking_tier(BASIC_MIN - 1) == StakingTier.NONE


def test_compute_tier_basic_boundary() -> None:
    assert compute_staking_tier(BASIC_MIN) == StakingTier.BASIC


def test_compute_tier_professional_boundary() -> None:
    assert compute_staking_tier(PROFESSIONAL_MIN - 1) == StakingTier.BASIC
    assert compute_staking_tier(PROFESSIONAL_MIN) == StakingTier.PROFESSIONAL


def test_compute_tier_enterprise_boundary() -> None:
    assert compute_staking_tier(ENTERPRISE_MIN - 1) == StakingTier.PROFESSIONAL
    assert compute_staking_tier(ENTERPRISE_MIN) == StakingTier.ENTERPRISE


def test_compute_tier_institutional_boundary() -> None:
    assert compute_staking_tier(INSTITUTIONAL_MIN - 1) == StakingTier.ENTERPRISE
    assert compute_staking_tier(INSTITUTIONAL_MIN) == StakingTier.INSTITUTIONAL
    assert compute_staking_tier(INSTITUTIONAL_MIN * 2) == StakingTier.INSTITUTIONAL
