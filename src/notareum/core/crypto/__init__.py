"""Cryptographic primitives: hashing, signing, and verification."""

from .hash import compute_resource_id_hash
from .signer import build_signing_message, personal_sign_hash, sign_message, sign_nota
from .verifier import (
    recover_signer_address,
    verify_nota_signature,
    verify_signature,
)

__all__ = [
    "build_signing_message",
    "compute_resource_id_hash",
    "personal_sign_hash",
    "recover_signer_address",
    "sign_message",
    "sign_nota",
    "verify_nota_signature",
    "verify_signature",
]
