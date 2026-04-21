"""NotaFileClient: .nota file operations wrapping notareum.core."""

from __future__ import annotations

import json
import time
from typing import Any

from eth_account import Account
from eth_account.messages import encode_defunct

from ..core.nota.builder import build_unsigned_nota
from ..core.nota.parser import parse_nota, serialize_nota
from ..core.nota.types import NotaMetadata, ResourceType, resolve_resource_type_id
from ..core.nota.validator import is_valid_nota, validate_nota


class NotaBuilder:
    """A .nota file builder with fluent chaining."""

    def __init__(self, unsigned: dict[str, Any]) -> None:
        self._unsigned: dict[str, Any] = unsigned
        self._signature: dict[str, Any] | None = None

    def sign(self, private_key: str) -> "NotaBuilder":
        """Sign the .nota file with a private key.

        The signing message is a canonical JSON string containing
        ``version``, ``resource``, ``chain``, ``type``, and ``timestamp``
        (matching the TypeScript SDK's :meth:`NotaBuilder.sign`).

        Args:
            private_key: 0x-prefixed private key hex string.

        Returns:
            This builder (for chaining).
        """
        acct = Account.from_key(private_key)
        timestamp = int(time.time())
        payload = {
            "version": self._unsigned["version"],
            "resource": self._unsigned["resource"],
            "chain": self._unsigned["chain"],
            "type": self._unsigned["type"],
            "timestamp": timestamp,
        }
        # JS JSON.stringify default (no spaces) is what the TS SDK uses.
        message = json.dumps(payload, separators=(",", ":"))
        signed = acct.sign_message(encode_defunct(text=message))
        self._signature = {
            "algorithm": "ECDSA",
            "curve": "secp256k1",
            "address": acct.address,
            "message": message,
            "signature": "0x" + signed.signature.hex(),
            "timestamp": timestamp,
        }
        return self

    def serialize(self) -> str:
        """Serialize the built NotaFile to a canonical JSON string."""
        return serialize_nota(self.build())

    def build(self) -> dict[str, Any]:
        """Return the raw NotaFile dict."""
        if self._signature is None:
            return {
                **self._unsigned,
                "signature": {
                    "algorithm": "ECDSA",
                    "curve": "secp256k1",
                    "address": "",
                    "message": "",
                    "signature": "",
                    "timestamp": 0,
                },
            }
        return {**self._unsigned, "signature": self._signature}

    def validate(self) -> "NotaBuilder":
        """Validate the built NotaFile. Raises NotaValidationError on failure."""
        validate_nota(self.build())
        return self


class NotaFileClient:
    """Client-side .nota file operations."""

    ResourceType = ResourceType

    def create(
        self,
        *,
        type: str,
        chain_id: int,
        chain_name: str,
        identifier: str,
        network: str | None = None,
        name: str | None = None,
        alias: str | None = None,
        description: str | None = None,
        resource_metadata: dict[str, Any] | None = None,
        issuer_name: str | None = None,
        issuer_entity_type: str | None = None,
    ) -> NotaBuilder:
        """Create a new .nota file builder.

        Args:
            type: Resource type string (e.g. ``"address"``).
            chain_id: EIP-155 chain ID.
            chain_name: Canonical chain name.
            identifier: Resource identifier string.
            network: Optional network qualifier.
            name: Optional human-readable resource name.
            alias: Optional alias.
            description: Optional description.
            resource_metadata: Optional type-specific metadata.
            issuer_name: Optional issuer name.
            issuer_entity_type: Optional issuer entity type.

        Returns:
            A :class:`NotaBuilder` for chaining.

        Raises:
            ValueError: If ``type`` is not a known resource type.
        """
        if resolve_resource_type_id(type) is None:
            raise ValueError(
                f'Unknown resource type "{type}". '
                "Register via register_resource_type() if governance-added."
            )
        meta = NotaMetadata(
            type=type,
            chain_name=chain_name,
            chain_id=chain_id,
            identifier=identifier,
            network=network,
            name=name,
            alias=alias,
            description=description,
            resource_metadata=resource_metadata,
            issuer_name=issuer_name,
            issuer_entity_type=issuer_entity_type,
        )
        unsigned = build_unsigned_nota(meta)
        return NotaBuilder(unsigned)

    def parse(self, content: str) -> dict[str, Any]:
        """Parse a .nota JSON string into a NotaFile dict."""
        return parse_nota(content)

    def validate(self, nota: dict[str, Any]) -> None:
        """Validate a NotaFile dict. Raises on failure."""
        validate_nota(nota)

    def is_valid(self, nota: dict[str, Any]) -> bool:
        """Return True if the NotaFile dict is valid; False otherwise."""
        return is_valid_nota(nota)

    def serialize(self, nota: dict[str, Any]) -> str:
        """Serialize a NotaFile dict to a canonical JSON string."""
        return serialize_nota(nota)
