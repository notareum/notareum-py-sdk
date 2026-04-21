"""Tests for resource type registration and status/level enums."""

from __future__ import annotations

from notareum.core.nota.types import (
    ResourceType,
    VerificationLevel,
    VerificationStatus,
    WELL_KNOWN_TYPE_STRINGS,
    is_valid_resource_type,
    is_valid_resource_type_id,
    register_resource_type,
    resolve_resource_type_id,
    resolve_resource_type_string,
)


def test_well_known_ids() -> None:
    assert ResourceType.ADDRESS == 0
    assert ResourceType.TRANSACTION == 1
    assert ResourceType.CONTRACT == 2
    assert ResourceType.IPFS == 3
    assert ResourceType.NFT == 4
    assert ResourceType.METADATA == 5


def test_well_known_strings() -> None:
    assert WELL_KNOWN_TYPE_STRINGS == (
        "address",
        "transaction",
        "contract",
        "ipfs",
        "nft",
        "metadata",
    )


def test_resolve_string_to_id() -> None:
    assert resolve_resource_type_id("address") == 0
    assert resolve_resource_type_id("metadata") == 5
    assert resolve_resource_type_id("nonexistent") is None


def test_resolve_id_to_string() -> None:
    assert resolve_resource_type_string(0) == "address"
    assert resolve_resource_type_string(5) == "metadata"
    assert resolve_resource_type_string(99) is None


def test_is_valid_type() -> None:
    assert is_valid_resource_type("address") is True
    assert is_valid_resource_type("???") is False


def test_is_valid_type_id() -> None:
    assert is_valid_resource_type_id(0) is True
    assert is_valid_resource_type_id(99) is False


def test_register_custom_type_round_trip() -> None:
    register_resource_type(100, "custom-one")
    assert resolve_resource_type_id("custom-one") == 100
    assert resolve_resource_type_string(100) == "custom-one"
    assert is_valid_resource_type("custom-one") is True
    assert is_valid_resource_type_id(100) is True


def test_verification_status_enum_values() -> None:
    assert VerificationStatus.UNVERIFIED == 0
    assert VerificationStatus.PENDING == 1
    assert VerificationStatus.VERIFIED == 2
    assert VerificationStatus.DISPUTED == 3
    assert VerificationStatus.REVOKED == 4


def test_verification_level_enum_values() -> None:
    assert VerificationLevel.BASIC == 0
    assert VerificationLevel.ENHANCED == 1
    assert VerificationLevel.INSTITUTIONAL == 2
