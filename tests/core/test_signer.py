"""Tests for signer utilities."""

from __future__ import annotations

import re

import pytest

from notareum.core.crypto.signer import (
    build_signing_message,
    personal_sign_hash,
    sign_message,
    sign_nota,
)
from notareum.core.crypto.verifier import recover_signer_address, verify_signature
from notareum.core.errors import NotaSignatureError


def _unsigned_nota() -> dict:
    return {
        "version": "1.0",
        "type": "address",
        "chain": {"name": "ethereum", "chainId": 1},
        "resource": {"identifier": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"},
        "verification": {"status": "unverified"},
    }


def test_build_signing_message_format() -> None:
    msg = build_signing_message(_unsigned_nota())
    assert msg == (
        "Notareum v1.0 | address:1:0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
    )


def test_build_signing_message_contract_type() -> None:
    nota = {
        "version": "1.0",
        "type": "contract",
        "chain": {"name": "polygon", "chainId": 137},
        "resource": {"identifier": "0xContractAddr"},
        "verification": {"status": "unverified"},
    }
    assert build_signing_message(nota) == "Notareum v1.0 | contract:137:0xContractAddr"


def test_sign_nota_returns_complete_signature(
    test_private_key: str, test_address: str
) -> None:
    sig = sign_nota(_unsigned_nota(), test_private_key)
    assert sig["algorithm"] == "ECDSA"
    assert sig["curve"] == "secp256k1"
    assert sig["address"] == test_address
    assert sig["message"] == build_signing_message(_unsigned_nota())
    assert re.match(r"^0x[0-9a-fA-F]{130}$", sig["signature"])
    assert sig["timestamp"] > 0


def test_sign_nota_signature_verifies(
    test_private_key: str, test_address: str
) -> None:
    sig = sign_nota(_unsigned_nota(), test_private_key)
    assert verify_signature(sig["message"], sig["signature"], test_address) is True


def test_sign_nota_raises_for_invalid_private_key() -> None:
    with pytest.raises(NotaSignatureError):
        sign_nota(_unsigned_nota(), "not_a_key")


def test_sign_message_returns_hex_signature(
    test_private_key: str, test_address: str
) -> None:
    sig = sign_message("Hello, Notareum!", test_private_key)
    assert re.match(r"^0x[0-9a-fA-F]{130}$", sig)
    recovered = recover_signer_address("Hello, Notareum!", sig)
    assert recovered == test_address


def test_sign_message_raises_for_bad_key() -> None:
    with pytest.raises(NotaSignatureError):
        sign_message("msg", "0xinvalid")


def test_personal_sign_hash_deterministic() -> None:
    h1 = personal_sign_hash("hello")
    h2 = personal_sign_hash("hello")
    assert h1 == h2
    assert len(h1) == 32


def test_personal_sign_hash_differs() -> None:
    h1 = personal_sign_hash("foo")
    h2 = personal_sign_hash("bar")
    assert h1 != h2
