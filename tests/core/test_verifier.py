"""Tests for verifier utilities."""

from __future__ import annotations

import re

import pytest
from eth_account import Account
from eth_account.messages import encode_defunct

from notareum.core.crypto.verifier import (
    recover_signer_address,
    verify_nota_signature,
    verify_signature,
)
from notareum.core.errors import NotaSignatureError


def _sign(message: str, private_key: str) -> str:
    acct = Account.from_key(private_key)
    signed = acct.sign_message(encode_defunct(text=message))
    return "0x" + signed.signature.hex()


def test_recover_signer_address(test_private_key: str, test_address: str) -> None:
    msg = "test message"
    sig = _sign(msg, test_private_key)
    assert recover_signer_address(msg, sig) == test_address


def test_recover_signer_address_raises_for_malformed_sig() -> None:
    with pytest.raises(NotaSignatureError):
        recover_signer_address("msg", "not_a_sig")


def test_recover_signer_address_checksummed(
    test_private_key: str,
) -> None:
    sig = _sign("checksummed?", test_private_key)
    recovered = recover_signer_address("checksummed?", sig)
    assert re.match(r"^0x[0-9a-fA-F]{40}$", recovered)


def test_verify_signature_valid(test_private_key: str, test_address: str) -> None:
    msg = "verify me"
    sig = _sign(msg, test_private_key)
    assert verify_signature(msg, sig, test_address) is True


def test_verify_signature_wrong_address(test_private_key: str) -> None:
    msg = "verify me"
    sig = _sign(msg, test_private_key)
    assert (
        verify_signature(msg, sig, "0x0000000000000000000000000000000000000001")
        is False
    )


def test_verify_signature_tampered_message(test_private_key: str, test_address: str) -> None:
    sig = _sign("original message", test_private_key)
    assert verify_signature("tampered message", sig, test_address) is False


def test_verify_signature_malformed_sig(test_address: str) -> None:
    assert verify_signature("msg", "not_a_sig", test_address) is False


def test_verify_signature_case_insensitive(
    test_private_key: str, test_address: str
) -> None:
    msg = "case test"
    sig = _sign(msg, test_private_key)
    assert verify_signature(msg, sig, test_address.lower()) is True
    assert verify_signature(msg, sig, test_address.upper()) is True


def test_verify_nota_signature_valid(
    test_private_key: str, test_address: str
) -> None:
    msg = "Notareum v1.0 | address:1:0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
    sig = _sign(msg, test_private_key)
    nota = {
        "version": "1.0",
        "type": "address",
        "chain": {"name": "ethereum", "chainId": 1},
        "resource": {"identifier": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"},
        "signature": {
            "algorithm": "ECDSA",
            "curve": "secp256k1",
            "address": test_address,
            "message": msg,
            "signature": sig,
            "timestamp": 1700000000,
        },
    }
    assert verify_nota_signature(nota) is True


def test_verify_nota_signature_mismatched_address(test_private_key: str) -> None:
    msg = "Notareum v1.0 | address:1:0xabc"
    sig = _sign(msg, test_private_key)
    nota = {
        "version": "1.0",
        "type": "address",
        "chain": {"name": "ethereum", "chainId": 1},
        "resource": {"identifier": "0xabc"},
        "signature": {
            "algorithm": "ECDSA",
            "curve": "secp256k1",
            "address": "0x0000000000000000000000000000000000000001",
            "message": msg,
            "signature": sig,
            "timestamp": 1700000000,
        },
    }
    assert verify_nota_signature(nota) is False


def test_verify_nota_signature_rejects_eddsa(
    test_private_key: str, test_address: str
) -> None:
    msg = "Notareum v1.0 | address:1:0xabc"
    sig = _sign(msg, test_private_key)
    nota = {
        "version": "1.0",
        "type": "address",
        "chain": {"name": "solana", "chainId": 0},
        "resource": {"identifier": "0xabc"},
        "signature": {
            "algorithm": "EdDSA",
            "curve": "ed25519",
            "address": test_address,
            "message": msg,
            "signature": sig,
            "timestamp": 1700000000,
        },
    }
    assert verify_nota_signature(nota) is False
