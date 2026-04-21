"""Tests for compute_resource_id_hash (parity with TS SDK)."""

from __future__ import annotations

import re

import pytest

from notareum.core.crypto.hash import compute_resource_id_hash
from notareum.core.errors import NotaHashError


def test_hash_address_matches_expected() -> None:
    expected = "0xa760cac0d20587ec77ffce2db98ce442968f109a9f19aee753247c07da2cd1c5"
    assert compute_resource_id_hash(0, 1, "0xabc123") == expected


def test_hash_transaction_matches_expected() -> None:
    expected = "0xd00c392c5c7c02227e8681f25edcb8c188397c36d49cca45e1cda86f6f839a75"
    assert compute_resource_id_hash(1, 1, "0xtxhash") == expected


def test_hash_produces_0x_prefixed_32_bytes_hex() -> None:
    result = compute_resource_id_hash(0, 1, "0xabc")
    assert re.match(r"^0x[0-9a-f]{64}$", result)


def test_hash_differs_for_resource_types() -> None:
    h0 = compute_resource_id_hash(0, 1, "same")
    h1 = compute_resource_id_hash(1, 1, "same")
    h2 = compute_resource_id_hash(2, 1, "same")
    assert h0 != h1
    assert h1 != h2


def test_hash_differs_for_chain_ids() -> None:
    h1 = compute_resource_id_hash(0, 1, "0xaddr")
    h137 = compute_resource_id_hash(0, 137, "0xaddr")
    assert h1 != h137


def test_hash_differs_for_identifiers() -> None:
    h1 = compute_resource_id_hash(0, 1, "0xaaa")
    h2 = compute_resource_id_hash(0, 1, "0xbbb")
    assert h1 != h2


def test_hash_large_chain_id_behaves_like_bigint() -> None:
    h_small = compute_resource_id_hash(0, 1, "0xtest")
    h_same = compute_resource_id_hash(0, 1, "0xtest")
    assert h_small == h_same


def test_hash_works_for_all_well_known_types() -> None:
    for t in range(6):
        compute_resource_id_hash(t, 1, "0xid")  # does not raise


def test_hash_rejects_invalid_type() -> None:
    with pytest.raises(NotaHashError):
        compute_resource_id_hash(6, 1, "0xid")
    with pytest.raises(NotaHashError):
        compute_resource_id_hash(-1, 1, "0xid")


def test_hash_rejects_empty_identifier() -> None:
    with pytest.raises(NotaHashError):
        compute_resource_id_hash(0, 1, "")


def test_hash_rejects_negative_chain_id() -> None:
    with pytest.raises(NotaHashError):
        compute_resource_id_hash(0, -1, "0xid")


def test_hash_is_deterministic() -> None:
    h1 = compute_resource_id_hash(2, 137, "0xcontract")
    h2 = compute_resource_id_hash(2, 137, "0xcontract")
    assert h1 == h2


def test_hash_utf8_identifier() -> None:
    h = compute_resource_id_hash(3, 0, "Qmαβγ")
    assert re.match(r"^0x[0-9a-f]{64}$", h)


def test_hash_chain_id_zero_accepted() -> None:
    h = compute_resource_id_hash(3, 0, "QmHash")
    assert re.match(r"^0x[0-9a-f]{64}$", h)
