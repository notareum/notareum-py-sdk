"""Tests for NotaFileClient and NotaBuilder."""

from __future__ import annotations

import json
import re

import pytest
from eth_account import Account
from eth_account.messages import encode_defunct

from notareum.clients.nota_file import NotaBuilder, NotaFileClient
from notareum.core.errors import NotaValidationError


def _client() -> NotaFileClient:
    return NotaFileClient()


def test_create_returns_builder() -> None:
    b = _client().create(
        type="address",
        chain_id=1,
        chain_name="ethereum",
        identifier="0xabc",
    )
    assert isinstance(b, NotaBuilder)


def test_create_rejects_unknown_type() -> None:
    with pytest.raises(ValueError):
        _client().create(
            type="nonexistent",
            chain_id=1,
            chain_name="ethereum",
            identifier="0xabc",
        )


def test_builder_produces_unsigned_with_placeholder() -> None:
    nota = _client().create(
        type="address", chain_id=1, chain_name="ethereum", identifier="0xabc"
    ).build()
    assert nota["signature"]["address"] == ""
    assert nota["signature"]["signature"] == ""
    assert nota["signature"]["timestamp"] == 0


def test_builder_sign_populates_signature(test_private_key: str, test_address: str) -> None:
    b = _client().create(
        type="address",
        chain_id=1,
        chain_name="ethereum",
        identifier="0xabc",
    ).sign(test_private_key)
    nota = b.build()
    assert nota["signature"]["address"] == test_address
    assert re.match(r"^0x[0-9a-fA-F]{130}$", nota["signature"]["signature"])
    assert nota["signature"]["timestamp"] > 0


def test_builder_sign_message_is_json_payload(
    test_private_key: str, test_address: str
) -> None:
    b = _client().create(
        type="address",
        chain_id=1,
        chain_name="ethereum",
        identifier="0xabc",
    ).sign(test_private_key)
    sig = b.build()["signature"]
    payload = json.loads(sig["message"])
    for key in ("version", "resource", "chain", "type", "timestamp"):
        assert key in payload
    # Signature recovers to the signer address
    recovered = Account.recover_message(
        encode_defunct(text=sig["message"]), signature=sig["signature"]
    )
    assert recovered == test_address


def test_builder_serialize_returns_sorted_json(test_private_key: str) -> None:
    serialized = (
        _client()
        .create(type="address", chain_id=1, chain_name="ethereum", identifier="0xabc")
        .sign(test_private_key)
        .serialize()
    )
    parsed = json.loads(serialized)
    assert list(parsed.keys()) == sorted(parsed.keys())


def test_builder_validate_passes_after_signing(test_private_key: str) -> None:
    (
        _client()
        .create(type="address", chain_id=1, chain_name="ethereum", identifier="0xabc")
        .sign(test_private_key)
        .validate()
    )


def test_builder_validate_raises_before_signing() -> None:
    b = _client().create(
        type="address",
        chain_id=1,
        chain_name="ethereum",
        identifier="0xabc",
    )
    with pytest.raises(NotaValidationError):
        b.validate()


def test_parse_round_trips(test_private_key: str) -> None:
    client = _client()
    serialized = (
        client.create(
            type="transaction", chain_id=137, chain_name="polygon", identifier="0xTxHash"
        )
        .sign(test_private_key)
        .serialize()
    )
    parsed = client.parse(serialized)
    assert parsed["type"] == "transaction"
    assert parsed["chain"]["chainId"] == 137


def test_is_valid_and_validate_agree(valid_nota: dict) -> None:
    client = _client()
    assert client.is_valid(valid_nota) is True
    client.validate(valid_nota)


def test_serialize_is_indented(valid_nota: dict) -> None:
    out = _client().serialize(valid_nota)
    assert "\n  " in out


def test_create_with_all_options(test_private_key: str) -> None:
    b = _client().create(
        type="nft",
        chain_id=1,
        chain_name="ethereum",
        identifier="0xcontract:42",
        network="mainnet",
        name="Cool NFT",
        alias="cool.nota",
        description="A cool NFT",
        resource_metadata={"rank": 1},
        issuer_name="Cool Labs",
        issuer_entity_type="organization",
    ).sign(test_private_key)
    nota = b.build()
    assert nota["type"] == "nft"
    assert nota["resource"]["alias"] == "cool.nota"
    assert nota["resource"]["metadata"] == {"rank": 1}
    assert nota["issuer"]["name"] == "Cool Labs"
    assert nota["issuer"]["entityType"] == "organization"


def test_resource_type_constant_exposed() -> None:
    client = _client()
    assert client.ResourceType.ADDRESS == 0
    assert client.ResourceType.METADATA == 5
