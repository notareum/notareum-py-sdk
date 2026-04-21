""".nota file validator.

Performs semantic validation on a parsed NotaFile dict.
"""

from __future__ import annotations

import json
from typing import Any

from ..constants import NOTA_MAX_METADATA_BYTES, NOTA_SCHEMA_VERSION
from ..errors import NotaValidationError
from .types import is_valid_resource_type


_VALID_STATUSES: tuple[str, ...] = (
    "unverified",
    "pending",
    "verified",
    "disputed",
    "revoked",
)
_VALID_LEVELS: tuple[str, ...] = ("basic", "enhanced", "institutional")
_VALID_ALGORITHMS: tuple[str, ...] = ("ECDSA", "EdDSA")
_VALID_CURVES: tuple[str, ...] = ("secp256k1", "ed25519")


def _is_integer(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_nota(nota: dict[str, Any]) -> None:
    """Validate a .nota file structure and field values.

    Args:
        nota: The file dict to validate.

    Raises:
        NotaValidationError: On the first invalid field found.
    """
    # version
    version = nota.get("version")
    if version != NOTA_SCHEMA_VERSION:
        raise NotaValidationError(
            "version",
            f'Unsupported version "{version}". Expected "{NOTA_SCHEMA_VERSION}".',
        )

    # type
    type_str = nota.get("type")
    if not isinstance(type_str, str) or not is_valid_resource_type(type_str):
        raise NotaValidationError(
            "type",
            f'Unknown resource type "{type_str}". Register custom types with register_resource_type().',
        )

    # chain
    chain = nota.get("chain")
    if not isinstance(chain, dict):
        raise NotaValidationError("chain", "Chain object is required.")
    chain_name = chain.get("name")
    if not isinstance(chain_name, str) or chain_name.strip() == "":
        raise NotaValidationError("chain.name", "Chain name must be a non-empty string.")
    chain_id = chain.get("chainId")
    if not _is_integer(chain_id) or chain_id < 0:
        raise NotaValidationError(
            "chain.chainId",
            "chainId must be a non-negative integer.",
        )

    # resource
    resource = nota.get("resource")
    if not isinstance(resource, dict):
        raise NotaValidationError("resource", "Resource object is required.")
    identifier = resource.get("identifier")
    if not isinstance(identifier, str) or identifier.strip() == "":
        raise NotaValidationError(
            "resource.identifier",
            "identifier must be a non-empty string.",
        )

    metadata = resource.get("metadata")
    if metadata is not None:
        meta_str = json.dumps(metadata, ensure_ascii=False)
        meta_bytes = len(meta_str.encode("utf-8"))
        if meta_bytes > NOTA_MAX_METADATA_BYTES:
            raise NotaValidationError(
                "resource.metadata",
                f"Metadata exceeds maximum size of {NOTA_MAX_METADATA_BYTES} bytes "
                f"(got {meta_bytes} bytes).",
            )

    # verification (optional)
    verification = nota.get("verification")
    if verification is not None:
        if not isinstance(verification, dict):
            raise NotaValidationError(
                "verification",
                "Verification must be an object when provided.",
            )
        status = verification.get("status")
        if status not in _VALID_STATUSES:
            raise NotaValidationError(
                "verification.status",
                f'Invalid status "{status}". Must be one of: {", ".join(_VALID_STATUSES)}.',
            )
        level = verification.get("level")
        if level is not None and level not in _VALID_LEVELS:
            raise NotaValidationError(
                "verification.level",
                f'Invalid level "{level}". Must be one of: {", ".join(_VALID_LEVELS)}.',
            )

    # signature
    signature = nota.get("signature")
    if not isinstance(signature, dict):
        raise NotaValidationError("signature", "Signature object is required.")
    algorithm = signature.get("algorithm")
    if algorithm not in _VALID_ALGORITHMS:
        raise NotaValidationError(
            "signature.algorithm",
            f'Invalid algorithm "{algorithm}". Must be one of: {", ".join(_VALID_ALGORITHMS)}.',
        )
    curve = signature.get("curve")
    if curve not in _VALID_CURVES:
        raise NotaValidationError(
            "signature.curve",
            f'Invalid curve "{curve}". Must be one of: {", ".join(_VALID_CURVES)}.',
        )
    address = signature.get("address")
    if not isinstance(address, str) or address.strip() == "":
        raise NotaValidationError(
            "signature.address",
            "Signing address must be a non-empty string.",
        )
    message = signature.get("message")
    if not isinstance(message, str) or message.strip() == "":
        raise NotaValidationError(
            "signature.message",
            "Message must be a non-empty string.",
        )
    sig = signature.get("signature")
    if not isinstance(sig, str) or sig.strip() == "":
        raise NotaValidationError(
            "signature.signature",
            "Signature must be a non-empty string.",
        )
    timestamp = signature.get("timestamp")
    if not _is_integer(timestamp) or timestamp <= 0:
        raise NotaValidationError(
            "signature.timestamp",
            "Timestamp must be a positive integer (Unix seconds).",
        )


def is_valid_nota(nota: dict[str, Any]) -> bool:
    """Return True if the NotaFile is valid; False otherwise.

    Does not raise.
    """
    try:
        validate_nota(nota)
        return True
    except NotaValidationError:
        return False
