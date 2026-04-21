"""StakingClient: wraps the NotareumValidatorStaking contract."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Any

from ..abi import NOTAREUM_VALIDATOR_STAKING_ABI
from ..core.errors import ContractCallError
from ._base import BaseClient


class ValidatorTier(IntEnum):
    """Validator tier (mirrors NotareumValidatorStaking.Tier)."""

    NONE = 0
    BRONZE = 1
    SILVER = 2
    GOLD = 3
    PLATINUM = 4


@dataclass
class ValidatorInfo:
    """On-chain validator info."""

    staked_amount: int
    tier: ValidatorTier
    is_active: bool
    slash_count: int
    daily_verifications: int
    last_verification_day: int
    unbonding_amount: int
    unbonding_end_time: int


class StakingClient(BaseClient):
    """Client for the on-chain NotareumValidatorStaking contract."""

    def __init__(self, address: str, provider: Any, account: Any | None = None) -> None:
        super().__init__(address, provider, NOTAREUM_VALIDATOR_STAKING_ABI, account)

    def stake(self, amount: int) -> str:
        """Stake NOTA tokens. Matches ``stake(uint256 amount)``."""
        self._require_account("stake")
        fn = self._contract.functions.stake(int(amount))
        return self._send_tx(fn, "stake")

    def unstake(self) -> str:
        """Initiate the unbonding process. Matches ``unstake()``."""
        self._require_account("unstake")
        fn = self._contract.functions.unstake()
        return self._send_tx(fn, "unstake")

    def claim_stake(self) -> str:
        """Claim unbonded tokens. Matches ``claimStake()``."""
        self._require_account("claim_stake")
        fn = self._contract.functions.claimStake()
        return self._send_tx(fn, "claimStake")

    def get_validator_info(self, address: str) -> ValidatorInfo:
        """Get full validator info for an address. Matches ``getValidator(address)``."""
        try:
            v = self._contract.functions.getValidator(
                self._provider.to_checksum_address(address)
            ).call()
        except Exception as err:
            raise ContractCallError("getValidator", err) from err

        return ValidatorInfo(
            staked_amount=int(v[0]),
            tier=ValidatorTier(int(v[1])),
            is_active=bool(v[2]),
            slash_count=int(v[3]),
            daily_verifications=int(v[4]),
            last_verification_day=int(v[5]),
            unbonding_amount=int(v[6]),
            unbonding_end_time=int(v[7]),
        )

    def get_tier(self, address: str) -> ValidatorTier:
        """Get the current tier for an address. Matches ``getTier(address)``."""
        try:
            t = self._contract.functions.getTier(
                self._provider.to_checksum_address(address)
            ).call()
        except Exception as err:
            raise ContractCallError("getTier", err) from err
        return ValidatorTier(int(t))

    def get_daily_verifications_remaining(self, address: str) -> int:
        """Get the remaining daily verifications for a validator."""
        try:
            return int(
                self._contract.functions.getDailyVerificationsRemaining(
                    self._provider.to_checksum_address(address)
                ).call()
            )
        except Exception as err:
            raise ContractCallError("getDailyVerificationsRemaining", err) from err

    def get_tier_threshold(self, tier: ValidatorTier | int) -> int:
        """Get the minimum stake required for a given tier."""
        try:
            return int(self._contract.functions.TIER_THRESHOLDS(int(tier)).call())
        except Exception as err:
            raise ContractCallError("TIER_THRESHOLDS", err) from err
