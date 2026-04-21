"""Tests for protocol constants (parity with TS)."""

from __future__ import annotations

from notareum.core import constants as c


def test_staking_minimums() -> None:
    assert c.BASIC_MIN == 10_000 * 10**18
    assert c.PROFESSIONAL_MIN == 50_000 * 10**18
    assert c.ENTERPRISE_MIN == 250_000 * 10**18
    assert c.INSTITUTIONAL_MIN == 1_000_000 * 10**18


def test_slash_bps() -> None:
    assert c.BASIC_SLASH_BPS == 2500
    assert c.PROFESSIONAL_SLASH_BPS == 3500
    assert c.ENTERPRISE_SLASH_BPS == 5000
    assert c.INSTITUTIONAL_SLASH_BPS == 7500


def test_reward_multipliers() -> None:
    assert c.BASIC_REWARD_MUL == 1000
    assert c.PROFESSIONAL_REWARD_MUL == 1500
    assert c.ENTERPRISE_REWARD_MUL == 2500
    assert c.INSTITUTIONAL_REWARD_MUL == 4000


def test_daily_limits() -> None:
    assert c.BASIC_DAILY_LIMIT == 100
    assert c.PROFESSIONAL_DAILY_LIMIT == 500
    assert c.ENTERPRISE_DAILY_LIMIT == 2500
    assert c.INSTITUTIONAL_DAILY_LIMIT is None


def test_unbonding_period() -> None:
    assert c.UNBONDING_PERIOD_SECONDS == 14 * 24 * 60 * 60


def test_quorum_sizes() -> None:
    assert c.QUORUM_BASIC == 3
    assert c.QUORUM_ENHANCED == 7
    assert c.QUORUM_INSTITUTIONAL == 15


def test_thresholds() -> None:
    assert c.THRESHOLD_BASIC == 6700
    assert c.THRESHOLD_ENHANCED == 7500
    assert c.THRESHOLD_INSTITUTIONAL == 7500
    assert c.BPS_DENOM == 10_000


def test_fees() -> None:
    assert c.FEE_BASIC == 100 * 10**18
    assert c.FEE_ENHANCED == 500 * 10**18
    assert c.FEE_INSTITUTIONAL == 2000 * 10**18


def test_rejection_refund_and_fee_model() -> None:
    assert c.REJECTION_REFUND_BPS == 5000
    assert c.DEFAULT_BURN_RATE == 1000
    assert c.MAX_BURN_RATE == 5000
    assert c.DEFAULT_TREASURY_RATE == 2000
    assert c.MAX_TREASURY_RATE == 5000


def test_bonds_and_reporter_reward() -> None:
    assert c.BOND_BASIC == 1_000 * 10**18
    assert c.BOND_ENHANCED == 5_000 * 10**18
    assert c.BOND_INSTITUTIONAL == 25_000 * 10**18
    assert c.REPORTER_REWARD_BPS == 1000


def test_venota_params() -> None:
    assert c.VENOTA_MIN_DURATION == 91 * 24 * 60 * 60
    assert c.VENOTA_MAX_DURATION == 1461 * 24 * 60 * 60
    assert c.VENOTA_MAX_MULTIPLIER == 10


def test_initial_supply() -> None:
    assert c.INITIAL_SUPPLY == 1_000_000_000 * 10**18


def test_nota_file_constants() -> None:
    assert c.NOTA_SCHEMA_VERSION == "1.0"
    assert c.NOTA_MIME_TYPE == "application/vnd.notareum.nota+json"
    assert c.NOTA_MAX_FILE_BYTES == 64 * 1024
    assert c.NOTA_MAX_METADATA_BYTES == 32 * 1024
    assert c.NOTA_SIGNATURE_PREFIX == "Notareum v1.0 | "
