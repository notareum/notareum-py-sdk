"""Tests for quorum logic."""

from __future__ import annotations

import pytest

from notareum.core.errors import QuorumError
from notareum.core.nota.types import VerificationLevel
from notareum.core.verification.quorum import (
    get_quorum_config,
    is_quorum_reached,
    min_approvals_to_pass,
    resolve_quorum,
)


def test_get_quorum_config_basic() -> None:
    config = get_quorum_config(VerificationLevel.BASIC)
    assert config.quorum_size == 3
    assert config.threshold_bps == 6700


def test_get_quorum_config_enhanced() -> None:
    config = get_quorum_config(VerificationLevel.ENHANCED)
    assert config.quorum_size == 7
    assert config.threshold_bps == 7500


def test_get_quorum_config_institutional() -> None:
    config = get_quorum_config(VerificationLevel.INSTITUTIONAL)
    assert config.quorum_size == 15
    assert config.threshold_bps == 7500


def test_is_quorum_reached_basic_below() -> None:
    assert is_quorum_reached(VerificationLevel.BASIC, 1, 1) is False
    assert is_quorum_reached(VerificationLevel.BASIC, 2, 0) is False
    assert is_quorum_reached(VerificationLevel.BASIC, 0, 2) is False


def test_is_quorum_reached_basic_at_or_above() -> None:
    assert is_quorum_reached(VerificationLevel.BASIC, 3, 0) is True
    assert is_quorum_reached(VerificationLevel.BASIC, 2, 1) is True
    assert is_quorum_reached(VerificationLevel.BASIC, 1, 2) is True
    assert is_quorum_reached(VerificationLevel.BASIC, 0, 3) is True


def test_is_quorum_reached_enhanced_below() -> None:
    assert is_quorum_reached(VerificationLevel.ENHANCED, 3, 3) is False
    assert is_quorum_reached(VerificationLevel.ENHANCED, 6, 0) is False


def test_is_quorum_reached_enhanced_at_or_above() -> None:
    assert is_quorum_reached(VerificationLevel.ENHANCED, 7, 0) is True
    assert is_quorum_reached(VerificationLevel.ENHANCED, 4, 3) is True


def test_is_quorum_reached_institutional_below() -> None:
    assert is_quorum_reached(VerificationLevel.INSTITUTIONAL, 7, 7) is False
    assert is_quorum_reached(VerificationLevel.INSTITUTIONAL, 14, 0) is False


def test_is_quorum_reached_institutional_at_or_above() -> None:
    assert is_quorum_reached(VerificationLevel.INSTITUTIONAL, 15, 0) is True
    assert is_quorum_reached(VerificationLevel.INSTITUTIONAL, 8, 7) is True


def test_resolve_basic_all_approve() -> None:
    assert resolve_quorum(VerificationLevel.BASIC, 3, 0) is True


def test_resolve_basic_two_out_of_three_fails() -> None:
    # 2/3 = 6666 bps < 6700
    assert resolve_quorum(VerificationLevel.BASIC, 2, 1) is False


def test_resolve_basic_one_out_of_three() -> None:
    assert resolve_quorum(VerificationLevel.BASIC, 1, 2) is False


def test_resolve_basic_zero_out_of_three() -> None:
    assert resolve_quorum(VerificationLevel.BASIC, 0, 3) is False


def test_resolve_basic_raises_when_quorum_not_reached() -> None:
    with pytest.raises(QuorumError):
        resolve_quorum(VerificationLevel.BASIC, 1, 1)
    with pytest.raises(QuorumError):
        resolve_quorum(VerificationLevel.BASIC, 2, 0)


def test_resolve_enhanced_all_approve() -> None:
    assert resolve_quorum(VerificationLevel.ENHANCED, 7, 0) is True


def test_resolve_enhanced_six_of_seven_passes() -> None:
    # 6/7 = 8571 >= 7500
    assert resolve_quorum(VerificationLevel.ENHANCED, 6, 1) is True


def test_resolve_enhanced_exact_75_percent_passes() -> None:
    # 6/8 = 7500 >= 7500
    assert resolve_quorum(VerificationLevel.ENHANCED, 6, 2) is True


def test_resolve_enhanced_five_of_seven_fails() -> None:
    # 5/7 = 7142 < 7500
    assert resolve_quorum(VerificationLevel.ENHANCED, 5, 2) is False


def test_resolve_enhanced_raises_when_quorum_not_reached() -> None:
    with pytest.raises(QuorumError):
        resolve_quorum(VerificationLevel.ENHANCED, 6, 0)


def test_resolve_institutional_all_approve() -> None:
    assert resolve_quorum(VerificationLevel.INSTITUTIONAL, 15, 0) is True


def test_resolve_institutional_twelve_of_fifteen_passes() -> None:
    # 12/15 = 8000 >= 7500
    assert resolve_quorum(VerificationLevel.INSTITUTIONAL, 12, 3) is True


def test_resolve_institutional_ten_of_fifteen_fails() -> None:
    # 10/15 = 6666 < 7500
    assert resolve_quorum(VerificationLevel.INSTITUTIONAL, 10, 5) is False


def test_resolve_institutional_raises_when_quorum_not_reached() -> None:
    with pytest.raises(QuorumError):
        resolve_quorum(VerificationLevel.INSTITUTIONAL, 14, 0)


def test_min_approvals_basic() -> None:
    assert min_approvals_to_pass(VerificationLevel.BASIC) == 3


def test_min_approvals_enhanced() -> None:
    assert min_approvals_to_pass(VerificationLevel.ENHANCED) == 6


def test_min_approvals_institutional() -> None:
    assert min_approvals_to_pass(VerificationLevel.INSTITUTIONAL) == 12
