"""Tests for .nota builder."""

from __future__ import annotations

from notareum.core.nota.builder import build_nota, build_unsigned_nota
from notareum.core.nota.types import NotaMetadata


def _base_meta() -> NotaMetadata:
    return NotaMetadata(
        type="address",
        chain_name="ethereum",
        chain_id=1,
        network="mainnet",
        identifier="0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        name="Vitalik",
    )


def _mock_signature() -> dict:
    return {
        "algorithm": "ECDSA",
        "curve": "secp256k1",
        "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        "message": (
            "Notareum v1.0 | address:1:0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
        ),
        "signature": "0x" + "a" * 130,
        "timestamp": 1700000000,
    }


def test_build_nota_full_structure() -> None:
    nota = build_nota(_base_meta(), _mock_signature())
    assert nota["version"] == "1.0"
    assert nota["type"] == "address"
    assert nota["chain"]["name"] == "ethereum"
    assert nota["chain"]["chainId"] == 1
    assert nota["chain"]["network"] == "mainnet"
    assert nota["resource"]["identifier"] == (
        "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
    )
    assert nota["resource"]["name"] == "Vitalik"
    assert nota["signature"] == _mock_signature()


def test_default_verification_status_is_unverified() -> None:
    nota = build_nota(_base_meta(), _mock_signature())
    assert nota["verification"]["status"] == "unverified"


def test_custom_verification_state() -> None:
    nota = build_nota(
        _base_meta(),
        _mock_signature(),
        verification={"status": "verified", "level": "basic"},
    )
    assert nota["verification"]["status"] == "verified"
    assert nota["verification"]["level"] == "basic"


def test_issuer_included_when_name_provided() -> None:
    meta = _base_meta()
    meta.issuer_name = "Notareum Labs"
    meta.issuer_entity_type = "organization"
    nota = build_nota(meta, _mock_signature())
    assert nota["issuer"]["name"] == "Notareum Labs"
    assert nota["issuer"]["entityType"] == "organization"
    assert nota["issuer"]["address"] == _mock_signature()["address"]
    assert nota["issuer"]["verified"] is False


def test_issuer_omitted_without_metadata() -> None:
    nota = build_nota(_base_meta(), _mock_signature())
    assert "issuer" not in nota


def test_optional_resource_fields_included() -> None:
    meta = _base_meta()
    meta.alias = "vitalik.nota"
    meta.description = "Vitalik's address"
    meta.resource_metadata = {"tag": "founder"}
    nota = build_nota(meta, _mock_signature())
    assert nota["resource"]["alias"] == "vitalik.nota"
    assert nota["resource"]["description"] == "Vitalik's address"
    assert nota["resource"]["metadata"] == {"tag": "founder"}


def test_optional_resource_fields_omitted() -> None:
    meta = NotaMetadata(
        type="transaction",
        chain_name="ethereum",
        chain_id=1,
        identifier="0xabc123",
    )
    nota = build_nota(meta, _mock_signature())
    assert "alias" not in nota["resource"]
    assert "description" not in nota["resource"]
    assert "metadata" not in nota["resource"]
    assert "network" not in nota["chain"]


def test_build_unsigned_nota_has_no_signature() -> None:
    unsigned = build_unsigned_nota(_base_meta())
    assert "signature" not in unsigned
    assert unsigned["version"] == "1.0"
    assert unsigned["type"] == "address"
    assert unsigned["verification"]["status"] == "unverified"


def test_build_unsigned_nota_issuer_empty_address() -> None:
    meta = _base_meta()
    meta.issuer_name = "Test Issuer"
    unsigned = build_unsigned_nota(meta)
    assert unsigned["issuer"]["address"] == ""
    assert unsigned["issuer"]["name"] == "Test Issuer"
