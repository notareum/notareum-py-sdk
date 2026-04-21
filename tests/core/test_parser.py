"""Tests for parser and serializer."""

from __future__ import annotations

import json

import pytest

from notareum.core.errors import NotaParseError
from notareum.core.nota.parser import parse_nota, serialize_nota


def _valid_json_obj() -> dict:
    return {
        "version": "1.0",
        "type": "address",
        "chain": {"name": "ethereum", "chainId": 1, "network": "mainnet"},
        "resource": {"identifier": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"},
        "signature": {
            "algorithm": "ECDSA",
            "curve": "secp256k1",
            "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "message": "Notareum v1.0 | address:1:0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "signature": "0x" + "a" * 130,
            "timestamp": 1700000000,
        },
    }


def test_parses_valid_json() -> None:
    result = parse_nota(json.dumps(_valid_json_obj()))
    assert result["version"] == "1.0"
    assert result["type"] == "address"
    assert result["chain"]["chainId"] == 1
    assert (
        result["resource"]["identifier"]
        == "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
    )


def test_parse_raises_for_invalid_json() -> None:
    with pytest.raises(NotaParseError):
        parse_nota("not json")
    with pytest.raises(NotaParseError):
        parse_nota("{bad json")


def test_parse_raises_for_non_object_root() -> None:
    with pytest.raises(NotaParseError):
        parse_nota('"string"')
    with pytest.raises(NotaParseError):
        parse_nota("[1,2,3]")
    with pytest.raises(NotaParseError):
        parse_nota("null")


def test_parse_raises_for_missing_version() -> None:
    obj = _valid_json_obj()
    obj.pop("version")
    with pytest.raises(NotaParseError):
        parse_nota(json.dumps(obj))


def test_parse_raises_for_missing_type() -> None:
    obj = _valid_json_obj()
    obj.pop("type")
    with pytest.raises(NotaParseError):
        parse_nota(json.dumps(obj))


def test_parse_raises_for_missing_chain() -> None:
    obj = _valid_json_obj()
    obj.pop("chain")
    with pytest.raises(NotaParseError):
        parse_nota(json.dumps(obj))


def test_parse_raises_for_missing_resource() -> None:
    obj = _valid_json_obj()
    obj.pop("resource")
    with pytest.raises(NotaParseError):
        parse_nota(json.dumps(obj))


def test_parse_raises_for_missing_signature() -> None:
    obj = _valid_json_obj()
    obj.pop("signature")
    with pytest.raises(NotaParseError):
        parse_nota(json.dumps(obj))


def test_parses_all_resource_types() -> None:
    for t in ("address", "transaction", "contract", "ipfs", "nft", "metadata"):
        obj = {**_valid_json_obj(), "type": t}
        assert parse_nota(json.dumps(obj))["type"] == t


def test_serialize_round_trips() -> None:
    serialized = serialize_nota(_valid_json_obj())
    parsed = json.loads(serialized)
    assert parsed["version"] == "1.0"
    assert parsed["type"] == "address"


def test_serialize_sorts_keys_alphabetically() -> None:
    serialized = serialize_nota(_valid_json_obj())
    parsed = json.loads(serialized)
    keys = list(parsed.keys())
    assert keys == sorted(keys)


def test_serialize_indented_two_spaces() -> None:
    serialized = serialize_nota(_valid_json_obj())
    assert "\n  " in serialized
