"""Shared pytest fixtures and helpers."""

from __future__ import annotations

from typing import Any

import pytest
from eth_account import Account

TEST_PRIVATE_KEY = (
    "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
)


@pytest.fixture(scope="session")
def test_private_key() -> str:
    """Well-known deterministic test private key (not for production)."""
    return TEST_PRIVATE_KEY


@pytest.fixture(scope="session")
def test_address() -> str:
    """Address derived from the session test private key."""
    return Account.from_key(TEST_PRIVATE_KEY).address


@pytest.fixture()
def valid_nota() -> dict[str, Any]:
    """Return a freshly-constructed valid NotaFile dict."""
    return {
        "version": "1.0",
        "type": "address",
        "chain": {"name": "ethereum", "chainId": 1},
        "resource": {
            "identifier": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        },
        "signature": {
            "algorithm": "ECDSA",
            "curve": "secp256k1",
            "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "message": (
                "Notareum v1.0 | address:1:"
                "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
            ),
            "signature": "0x" + "a" * 130,
            "timestamp": 1700000000,
        },
    }
