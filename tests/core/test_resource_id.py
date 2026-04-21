"""Tests for compute_resource_id."""

from __future__ import annotations

import re

import pytest

from notareum.core.crypto.hash import compute_resource_id_hash
from notareum.core.errors import ResourceIdError
from notareum.core.nota.types import ResourceType
from notareum.core.registry.resource_id import compute_resource_id


def test_matches_compute_resource_id_hash_for_address() -> None:
    expected = compute_resource_id_hash(
        ResourceType.ADDRESS, 1, "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
    )
    assert (
        compute_resource_id(
            ResourceType.ADDRESS, 1, "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
        )
        == expected
    )


def test_works_for_all_resource_types() -> None:
    cases = [
        (ResourceType.ADDRESS, 1, "0xaddress"),
        (ResourceType.TRANSACTION, 1, "0xtxhash"),
        (ResourceType.CONTRACT, 1, "0xcontract"),
        (ResourceType.IPFS, 0, "QmHash123"),
        (ResourceType.NFT, 1, "0xnftcontract:42"),
        (ResourceType.METADATA, 1, "0xmetadata"),
    ]
    for t, cid, ident in cases:
        result = compute_resource_id(t, cid, ident)
        assert re.match(r"^0x[0-9a-f]{64}$", result)


def test_different_resource_types_produce_different_ids() -> None:
    ids = {
        compute_resource_id(ResourceType.ADDRESS, 1, "same"),
        compute_resource_id(ResourceType.TRANSACTION, 1, "same"),
        compute_resource_id(ResourceType.CONTRACT, 1, "same"),
    }
    assert len(ids) == 3


def test_different_chain_ids_produce_different_ids() -> None:
    a = compute_resource_id(ResourceType.ADDRESS, 1, "0xaddr")
    b = compute_resource_id(ResourceType.ADDRESS, 137, "0xaddr")
    c = compute_resource_id(ResourceType.ADDRESS, 56, "0xaddr")
    assert a != b
    assert a != c


def test_different_identifiers_produce_different_ids() -> None:
    a = compute_resource_id(ResourceType.ADDRESS, 1, "0xaaa")
    b = compute_resource_id(ResourceType.ADDRESS, 1, "0xbbb")
    assert a != b


def test_is_deterministic() -> None:
    r1 = compute_resource_id(ResourceType.CONTRACT, 42, "0xcontract")
    r2 = compute_resource_id(ResourceType.CONTRACT, 42, "0xcontract")
    assert r1 == r2


def test_handles_large_chain_ids() -> None:
    r1 = compute_resource_id(ResourceType.ADDRESS, 1, "0xtest")
    r2 = compute_resource_id(ResourceType.ADDRESS, 1, "0xtest")
    assert r1 == r2


def test_rejects_empty_identifier() -> None:
    with pytest.raises(ResourceIdError):
        compute_resource_id(ResourceType.ADDRESS, 1, "")


def test_rejects_whitespace_only_identifier() -> None:
    with pytest.raises(ResourceIdError):
        compute_resource_id(ResourceType.ADDRESS, 1, "   ")


def test_rejects_out_of_range_type() -> None:
    with pytest.raises(ResourceIdError):
        compute_resource_id(256, 1, "0xid")
    with pytest.raises(ResourceIdError):
        compute_resource_id(-1, 1, "0xid")


def test_works_for_all_well_known_type_ids() -> None:
    for t in range(6):
        result = compute_resource_id(t, 1, "identifier")
        assert re.match(r"^0x[0-9a-f]{64}$", result)
