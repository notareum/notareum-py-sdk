"""EIP-191 personal sign for .nota files.

Signs the canonical message derived from a NotaFile using eth_account
(eth_sign / personal_sign). The message format uses
``NOTA_SIGNATURE_PREFIX`` to namespace the payload.
"""

from __future__ import annotations

import time
from typing import Any

from eth_account import Account
from eth_account.messages import encode_defunct

from ..constants import NOTA_SIGNATURE_PREFIX
from ..errors import NotaSignatureError


def build_signing_message(nota: dict[str, Any]) -> str:
    """Build the canonical signing message for a .nota file.

    Format: ``Notareum v1.0 | <type>:<chainId>:<identifier>``

    Args:
        nota: An unsigned NotaFile dict (without a signature field).

    Returns:
        The canonical signing message.
    """
    type_str = nota["type"]
    chain_id = nota["chain"]["chainId"]
    identifier = nota["resource"]["identifier"]
    return f"{NOTA_SIGNATURE_PREFIX}{type_str}:{chain_id}:{identifier}"


def _load_account(private_key: str) -> Account:
    try:
        return Account.from_key(private_key)
    except Exception as err:
        raise NotaSignatureError(f"Invalid private key: {err}") from err


def sign_nota(nota: dict[str, Any], private_key: str) -> dict[str, Any]:
    """Sign a .nota file using EIP-191 personal sign.

    Args:
        nota: The unsigned nota file dict (without signature field).
        private_key: 0x-prefixed 32-byte private key hex string.

    Returns:
        A complete NotaSignature dict.

    Raises:
        NotaSignatureError: If the private key is invalid.
    """
    acct = _load_account(private_key)
    message = build_signing_message(nota)
    encoded = encode_defunct(text=message)
    signed = acct.sign_message(encoded)
    signature_hex = "0x" + signed.signature.hex()
    timestamp = int(time.time())

    return {
        "algorithm": "ECDSA",
        "curve": "secp256k1",
        "address": acct.address,
        "message": message,
        "signature": signature_hex,
        "timestamp": timestamp,
    }


def sign_message(message: str, private_key: str) -> str:
    """Sign an arbitrary message using EIP-191 personal sign.

    Args:
        message: The message string to sign.
        private_key: 0x-prefixed private key.

    Returns:
        The 0x-prefixed 65-byte ECDSA signature hex string.
    """
    acct = _load_account(private_key)
    encoded = encode_defunct(text=message)
    signed = acct.sign_message(encoded)
    return "0x" + signed.signature.hex()


def personal_sign_hash(message: str) -> bytes:
    """Return the EIP-191 message hash for a given message string.

    Equivalent to ``keccak256("\\x19Ethereum Signed Message:\\n" + len + message)``.
    """
    encoded = encode_defunct(text=message)
    # encoded has body (the message bytes); build the prefixed payload.
    body = encoded.body
    prefix = b"\x19Ethereum Signed Message:\n" + str(len(body)).encode("ascii")
    from eth_utils import keccak as _keccak

    return _keccak(prefix + body)
