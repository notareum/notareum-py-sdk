""".nota file builder.

Builds NotaFile dicts programmatically with sensible defaults.
"""

from __future__ import annotations

from typing import Any

from ..constants import NOTA_SCHEMA_VERSION
from .types import NotaMetadata


def _build_chain(meta: NotaMetadata) -> dict[str, Any]:
    chain: dict[str, Any] = {"name": meta.chain_name, "chainId": meta.chain_id}
    if meta.network:
        chain["network"] = meta.network
    return chain


def _build_resource(meta: NotaMetadata) -> dict[str, Any]:
    resource: dict[str, Any] = {"identifier": meta.identifier}
    if meta.name:
        resource["name"] = meta.name
    if meta.alias:
        resource["alias"] = meta.alias
    if meta.description:
        resource["description"] = meta.description
    if meta.resource_metadata is not None:
        resource["metadata"] = meta.resource_metadata
    return resource


def build_nota(
    meta: NotaMetadata,
    signature: dict[str, Any],
    verification: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a complete NotaFile dict from metadata and a signature.

    Args:
        meta: Resource metadata.
        signature: Completed signature dict (from the signer module).
        verification: Optional verification state. Defaults to
            ``{"status": "unverified"}``.

    Returns:
        A complete NotaFile dict.
    """
    nota: dict[str, Any] = {
        "version": NOTA_SCHEMA_VERSION,
        "type": meta.type,
        "chain": _build_chain(meta),
        "resource": _build_resource(meta),
        "signature": signature,
    }

    if verification is not None:
        nota["verification"] = verification
    else:
        nota["verification"] = {"status": "unverified"}

    if meta.issuer_entity_type is not None or meta.issuer_name is not None:
        issuer: dict[str, Any] = {"address": signature.get("address", "")}
        if meta.issuer_name:
            issuer["name"] = meta.issuer_name
        if meta.issuer_entity_type:
            issuer["entityType"] = meta.issuer_entity_type
        issuer["verified"] = False
        nota["issuer"] = issuer

    return nota


def build_unsigned_nota(meta: NotaMetadata) -> dict[str, Any]:
    """Create an unsigned .nota file (no signature field).

    Use this to construct the file structure before signing.

    Args:
        meta: Resource metadata.

    Returns:
        A NotaFile dict without a ``signature`` field.
    """
    nota: dict[str, Any] = {
        "version": NOTA_SCHEMA_VERSION,
        "type": meta.type,
        "chain": _build_chain(meta),
        "resource": _build_resource(meta),
        "verification": {"status": "unverified"},
    }

    if meta.issuer_name or meta.issuer_entity_type:
        issuer: dict[str, Any] = {"address": ""}
        if meta.issuer_name:
            issuer["name"] = meta.issuer_name
        if meta.issuer_entity_type:
            issuer["entityType"] = meta.issuer_entity_type
        issuer["verified"] = False
        nota["issuer"] = issuer

    return nota
