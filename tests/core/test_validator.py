"""Tests for .nota validator."""

from __future__ import annotations

import pytest

from notareum.core.errors import NotaValidationError
from notareum.core.nota.validator import is_valid_nota, validate_nota


def _valid() -> dict:
    return {
        "version": "1.0",
        "type": "address",
        "chain": {"name": "ethereum", "chainId": 1},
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


def test_accepts_valid() -> None:
    validate_nota(_valid())  # does not raise


def test_rejects_unsupported_version() -> None:
    n = _valid()
    n["version"] = "2.0"
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_invalid_resource_type() -> None:
    n = _valid()
    n["type"] = "invalid_type"
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_accepts_all_valid_resource_types() -> None:
    for t in ("address", "transaction", "contract", "ipfs", "nft", "metadata"):
        n = {**_valid(), "type": t}
        validate_nota(n)


def test_rejects_missing_chain() -> None:
    n = _valid()
    n["chain"] = None
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_empty_chain_name() -> None:
    n = _valid()
    n["chain"]["name"] = ""
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_negative_chain_id() -> None:
    n = _valid()
    n["chain"]["chainId"] = -1
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_non_integer_chain_id() -> None:
    n = _valid()
    n["chain"]["chainId"] = 1.5
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_empty_resource_identifier() -> None:
    n = _valid()
    n["resource"]["identifier"] = ""
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_metadata_exceeding_32kb() -> None:
    n = _valid()
    n["resource"]["metadata"] = {"data": "x" * (33 * 1024)}
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_accepts_metadata_within_32kb() -> None:
    n = _valid()
    n["resource"]["metadata"] = {"data": "x" * 100}
    validate_nota(n)


def test_rejects_invalid_verification_status() -> None:
    n = _valid()
    n["verification"] = {"status": "invalid"}
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_invalid_verification_level() -> None:
    n = _valid()
    n["verification"] = {"status": "pending", "level": "ultra"}
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_accepts_all_valid_statuses() -> None:
    for s in ("unverified", "pending", "verified", "disputed", "revoked"):
        n = {**_valid(), "verification": {"status": s}}
        validate_nota(n)


def test_rejects_invalid_signature_algorithm() -> None:
    n = _valid()
    n["signature"]["algorithm"] = "RSA"
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_invalid_signature_curve() -> None:
    n = _valid()
    n["signature"]["curve"] = "p256"
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_empty_signing_address() -> None:
    n = _valid()
    n["signature"]["address"] = ""
    with pytest.raises(NotaValidationError):
        validate_nota(n)


def test_rejects_non_positive_timestamp() -> None:
    n = _valid()
    n["signature"]["timestamp"] = 0
    with pytest.raises(NotaValidationError):
        validate_nota(n)
    n2 = _valid()
    n2["signature"]["timestamp"] = -1
    with pytest.raises(NotaValidationError):
        validate_nota(n2)


def test_is_valid_nota_true_for_valid() -> None:
    assert is_valid_nota(_valid()) is True


def test_is_valid_nota_false_for_invalid() -> None:
    n = _valid()
    n["version"] = "99.0"
    assert is_valid_nota(n) is False
