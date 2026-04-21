"""Signature verification utilities.

Recovers the signing address from an EIP-191 personal sign signature
and checks it against an expected address.
"""

from __future__ import annotations

from typing import Any

from eth_account import Account
from eth_account.messages import encode_defunct

from ..errors import NotaSignatureError


def recover_signer_address(message: str, signature: str) -> str:
    """Recover the address that signed a message using EIP-191 personal sign.

    Args:
        message: The original message string that was signed.
        signature: 0x-prefixed 65-byte ECDSA signature hex.

    Returns:
        Checksummed Ethereum address of the signer.

    Raises:
        NotaSignatureError: If recovery fails.
    """
    try:
        encoded = encode_defunct(text=message)
        return Account.recover_message(encoded, signature=signature)
    except Exception as err:
        raise NotaSignatureError(
            f"Failed to recover signer address: {err}"
        ) from err


def verify_signature(
    message: str,
    signature: str,
    expected_address: str,
) -> bool:
    """Verify that a signature was made by a specific address.

    Args:
        message: The original signed message.
        signature: 0x-prefixed 65-byte ECDSA signature.
        expected_address: Ethereum address to check against (case-insensitive).

    Returns:
        True if the signature is valid for the expected address.
    """
    try:
        recovered = recover_signer_address(message, signature)
        return recovered.lower() == expected_address.lower()
    except NotaSignatureError:
        return False
    except Exception:
        return False


def verify_nota_signature(nota: dict[str, Any]) -> bool:
    """Verify the signature embedded in a NotaFile.

    Args:
        nota: The complete NotaFile including the signature section.

    Returns:
        True if the embedded signature is valid for the embedded address.
    """
    sig = nota.get("signature") or {}
    if sig.get("algorithm") != "ECDSA" or sig.get("curve") != "secp256k1":
        # Only ECDSA/secp256k1 supported for on-chain verification
        return False
    return verify_signature(
        sig.get("message", ""),
        sig.get("signature", ""),
        sig.get("address", ""),
    )
