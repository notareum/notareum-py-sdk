"""Tests for the top-level ``Notareum`` entry point and on-chain clients.

The on-chain clients are exercised against a mocked Web3 provider so we
don't require a live node. The mock mirrors the minimal surface used by
the clients: ``eth.contract``, ``to_checksum_address``, ``eth.get_transaction_count``,
and ``eth.send_raw_transaction``.
"""

from __future__ import annotations

from typing import Any

import pytest
from eth_account import Account

from notareum import Notareum
from notareum.clients import (
    FeeClient,
    GovernanceClient,
    NotaFileClient,
    RegistryClient,
    StakingClient,
    ValidatorTier,
    VerificationClient,
)
from notareum.core.errors import ConfigurationError, ContractCallError, SignerRequiredError
from notareum.core.nota.types import VerificationLevel


# ---------------------------------------------------------------------------
# Mock web3 primitives
# ---------------------------------------------------------------------------


class MockContractFunction:
    def __init__(self, name: str, return_value: Any = None) -> None:
        self.name = name
        self.return_value = return_value
        self.call_args: tuple | None = None

    def call(self) -> Any:
        if isinstance(self.return_value, Exception):
            raise self.return_value
        return self.return_value

    def build_transaction(self, overrides: dict[str, Any]) -> dict[str, Any]:
        return {
            "to": "0x0000000000000000000000000000000000000001",
            "nonce": overrides.get("nonce", 0),
            "from": overrides.get("from"),
            "value": 0,
            "gas": 21000,
            "maxFeePerGas": 10**9,
            "maxPriorityFeePerGas": 10**9,
            "chainId": 1,
            "data": "0x",
        }


class MockFunctionsNamespace:
    def __init__(self, returns: dict[str, Any]) -> None:
        self._returns = returns

    def __getattr__(self, name: str) -> Any:
        # Return a callable that captures positional args and yields an MCF
        returns = self._returns

        def factory(*args: Any, **_kwargs: Any) -> MockContractFunction:
            fn = MockContractFunction(name, returns.get(name))
            fn.call_args = args
            return fn

        return factory


class MockContract:
    def __init__(self, returns: dict[str, Any]) -> None:
        self.functions = MockFunctionsNamespace(returns)


class MockEth:
    def __init__(self, returns: dict[str, Any]) -> None:
        self._returns = returns
        self.sent_raw: list[bytes] = []

    def contract(self, address: str, abi: list[dict[str, Any]]) -> MockContract:
        return MockContract(self._returns)

    def get_transaction_count(self, address: str) -> int:
        return 7

    def send_raw_transaction(self, raw: bytes) -> bytes:
        self.sent_raw.append(raw)
        return b"\x11" * 32


class MockProvider:
    def __init__(self, returns: dict[str, Any] | None = None) -> None:
        self.eth = MockEth(returns or {})

    def to_checksum_address(self, address: str) -> str:
        # Minimal: return the input verbatim (tests don't rely on checksumming)
        return address


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------


def _full_contracts() -> dict[str, str]:
    return {
        "access_manager": "0x0000000000000000000000000000000000000001",
        "nota_token": "0x0000000000000000000000000000000000000002",
        "ve_nota": "0x0000000000000000000000000000000000000003",
        "validator_staking": "0x0000000000000000000000000000000000000004",
        "nota_registry": "0x0000000000000000000000000000000000000005",
        "verification_engine": "0x0000000000000000000000000000000000000006",
        "slashing_manager": "0x0000000000000000000000000000000000000007",
        "fee_manager": "0x0000000000000000000000000000000000000008",
    }


# ---------------------------------------------------------------------------
# Notareum top-level tests
# ---------------------------------------------------------------------------


def test_notareum_requires_provider() -> None:
    with pytest.raises(ConfigurationError):
        Notareum(provider=None, contracts=_full_contracts())


def test_notareum_requires_contracts_mapping() -> None:
    with pytest.raises(ConfigurationError):
        Notareum(provider=MockProvider(), contracts="not-a-mapping")  # type: ignore[arg-type]


def test_notareum_missing_address_raises() -> None:
    contracts = _full_contracts()
    contracts.pop("nota_registry")
    with pytest.raises(ConfigurationError):
        Notareum(provider=MockProvider(), contracts=contracts)


def test_notareum_exposes_all_clients() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    assert isinstance(ntm.nota, NotaFileClient)
    assert isinstance(ntm.registry, RegistryClient)
    assert isinstance(ntm.verification, VerificationClient)
    assert isinstance(ntm.staking, StakingClient)
    assert isinstance(ntm.governance, GovernanceClient)
    assert isinstance(ntm.fee, FeeClient)


def test_notareum_account_default_none() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    assert ntm.account is None


def test_notareum_account_passes_through(test_private_key: str) -> None:
    acct = Account.from_key(test_private_key)
    ntm = Notareum(
        provider=MockProvider(), contracts=_full_contracts(), account=acct
    )
    assert ntm.account is acct
    assert ntm.provider is not None


# ---------------------------------------------------------------------------
# Registry client tests
# ---------------------------------------------------------------------------


def test_registry_register_resource_requires_signer() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    with pytest.raises(SignerRequiredError):
        ntm.registry.register_resource(0, 1, "0xabc", b"\x00" * 32)


def test_registry_register_resource_sends_tx(test_private_key: str) -> None:
    provider = MockProvider(returns={})
    acct = Account.from_key(test_private_key)
    ntm = Notareum(
        provider=provider, contracts=_full_contracts(), account=acct
    )
    tx_hash = ntm.registry.register_resource(0, 1, "0xabc", b"\x00" * 32, alias="a")
    assert isinstance(tx_hash, str)
    assert len(provider.eth.sent_raw) == 1


def test_registry_resolve_alias_returns_hex() -> None:
    provider = MockProvider(returns={"resolveAlias": b"\x01" * 32})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    result = ntm.registry.resolve_alias("alice.nota")
    assert result == "0x" + "01" * 32


def test_registry_is_valid_resource_type() -> None:
    provider = MockProvider(returns={"validResourceTypes": True})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.registry.is_valid_resource_type(0) is True


def test_registry_get_resource_type_name() -> None:
    provider = MockProvider(returns={"resourceTypeNames": "address"})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.registry.get_resource_type_name(0) == "address"


def test_registry_compute_resource_id_local() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    assert (
        ntm.registry.compute_resource_id(0, 1, "0xabc123")
        == "0xa760cac0d20587ec77ffce2db98ce442968f109a9f19aee753247c07da2cd1c5"
    )


def test_registry_get_resource_decodes_tuple() -> None:
    tuple_return = (
        b"\xaa" * 32,  # resourceId
        "0xOwnerAddr",
        0,
        1,
        b"0xabc",
        "alice.nota",
        2,
        1700000000,
        b"\xbb" * 32,
    )
    provider = MockProvider(returns={"getResource": tuple_return})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    info = ntm.registry.get_resource(b"\xaa" * 32)
    assert info.owner == "0xOwnerAddr"
    assert info.resource_type == 0
    assert info.chain_id == 1
    assert info.identifier == "0xabc"
    assert info.alias == "alice.nota"
    assert info.verification_status == 2
    assert info.registered_at == 1700000000


def test_registry_read_error_wrapped() -> None:
    provider = MockProvider(returns={"resourceTypeNames": RuntimeError("boom")})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    with pytest.raises(ContractCallError):
        ntm.registry.get_resource_type_name(0)


# ---------------------------------------------------------------------------
# Verification client tests
# ---------------------------------------------------------------------------


def test_verification_request_requires_signer() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    with pytest.raises(SignerRequiredError):
        ntm.verification.request_verification(b"\x00" * 32, VerificationLevel.BASIC)


def test_verification_get_fee_dispatches_by_level() -> None:
    provider = MockProvider(
        returns={
            "FEE_BASIC": 100,
            "FEE_ENHANCED": 500,
            "FEE_INSTITUTIONAL": 2000,
        }
    )
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.verification.get_verification_fee(VerificationLevel.BASIC) == 100
    assert ntm.verification.get_verification_fee(VerificationLevel.ENHANCED) == 500
    assert (
        ntm.verification.get_verification_fee(VerificationLevel.INSTITUTIONAL)
        == 2000
    )


def test_verification_get_request_decodes_tuple() -> None:
    provider = MockProvider(
        returns={"getRequest": (b"\xaa" * 32, 1, "0xRequester", 500, 3, 1, False)}
    )
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    req = ntm.verification.get_verification_request(1)
    assert req.level == 1
    assert req.requester == "0xRequester"
    assert req.fee_deposited == 500
    assert req.approvals == 3
    assert req.rejections == 1
    assert req.resolved is False


# ---------------------------------------------------------------------------
# Staking client tests
# ---------------------------------------------------------------------------


def test_staking_stake_requires_signer() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    with pytest.raises(SignerRequiredError):
        ntm.staking.stake(10)


def test_staking_get_validator_decodes_tuple() -> None:
    tup = (10_000, 2, True, 0, 5, 12345, 0, 0)
    provider = MockProvider(returns={"getValidator": tup})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    info = ntm.staking.get_validator_info("0xabc")
    assert info.staked_amount == 10_000
    assert info.tier == ValidatorTier.SILVER
    assert info.is_active is True
    assert info.slash_count == 0


def test_staking_get_tier_returns_enum() -> None:
    provider = MockProvider(returns={"getTier": 3})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.staking.get_tier("0xabc") == ValidatorTier.GOLD


def test_staking_tier_threshold() -> None:
    provider = MockProvider(returns={"TIER_THRESHOLDS": 10_000})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.staking.get_tier_threshold(ValidatorTier.BRONZE) == 10_000


def test_staking_daily_remaining() -> None:
    provider = MockProvider(returns={"getDailyVerificationsRemaining": 50})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.staking.get_daily_verifications_remaining("0xabc") == 50


# ---------------------------------------------------------------------------
# Governance client tests
# ---------------------------------------------------------------------------


def test_governance_lock_requires_signer() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    with pytest.raises(SignerRequiredError):
        ntm.governance.lock(1000, 3600)


def test_governance_voting_power() -> None:
    provider = MockProvider(returns={"votingPower": 999})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.governance.get_voting_power("0xabc") == 999


def test_governance_get_lock() -> None:
    provider = MockProvider(returns={"getLock": (1_000, 1700_000_000, 500)})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    lock = ntm.governance.get_lock(1)
    assert lock.lock_id == 1
    assert lock.amount == 1_000
    assert lock.unlock_time == 1700_000_000
    assert lock.voting_power == 500


def test_governance_total_supply() -> None:
    provider = MockProvider(returns={"totalSupply": 10**24})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.governance.get_total_supply() == 10**24


# ---------------------------------------------------------------------------
# Fee client tests
# ---------------------------------------------------------------------------


def test_fee_get_verification_fee() -> None:
    provider = MockProvider(returns={"getVerificationFee": 100})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.fee.get_verification_fee(0) == 100


def test_fee_set_verification_fee_requires_signer() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    with pytest.raises(SignerRequiredError):
        ntm.fee.set_verification_fee(0, 500)


def test_fee_get_fee_config_combined() -> None:
    provider = MockProvider(
        returns={
            "getVerificationFee": 100,
            "aliasFee": 10,
            "disputeBond": 1000,
            "feeCollector": "0xCollector",
        }
    )
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    cfg = ntm.fee.get_fee_config()
    assert cfg.verification_fee == 100
    assert cfg.alias_fee == 10
    assert cfg.dispute_bond == 1000
    assert cfg.fee_collector == "0xCollector"


def test_fee_get_collector() -> None:
    provider = MockProvider(returns={"feeCollector": "0xCollector"})
    ntm = Notareum(provider=provider, contracts=_full_contracts())
    assert ntm.fee.get_fee_collector() == "0xCollector"


def test_fee_set_alias_fee_requires_signer() -> None:
    ntm = Notareum(provider=MockProvider(), contracts=_full_contracts())
    with pytest.raises(SignerRequiredError):
        ntm.fee.set_alias_fee(1000)
