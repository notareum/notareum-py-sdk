"""Resource ID computation matching NotareumNotaRegistry._computeResourceId exactly.

Contract implementation::

    keccak256(abi.encodePacked(resourceType, chainId, identifier))

Where:
    resourceType is uint8 (enum packed as 1 byte by Solidity)
    chainId is uint256 (32 bytes, big-endian)
    identifier is bytes (variable length, no length prefix)
"""

from __future__ import annotations

from eth_utils import keccak

from ..errors import NotaHashError


def compute_resource_id_hash(
    resource_type: int,
    chain_id: int,
    identifier: str,
) -> str:
    """Compute the resource ID for a resource type, chain ID, and identifier.

    Matches ``NotareumNotaRegistry._computeResourceId`` exactly.

    Args:
        resource_type: Numeric resource type (0-5 for well-known types).
        chain_id: Chain ID as a non-negative integer.
        identifier: Resource identifier string (UTF-8 encoded as bytes).

    Returns:
        bytes32 hex string (0x-prefixed, lowercase).

    Raises:
        NotaHashError: On invalid inputs.
    """
    if isinstance(resource_type, bool) or not isinstance(resource_type, int):
        raise NotaHashError(
            f"Invalid resourceType: {resource_type}. Must be integer 0-5."
        )
    if resource_type < 0 or resource_type > 5:
        raise NotaHashError(
            f"Invalid resourceType: {resource_type}. Must be integer 0-5."
        )
    if not isinstance(identifier, str) or len(identifier) == 0:
        raise NotaHashError("identifier must be a non-empty string.")

    if isinstance(chain_id, bool) or not isinstance(chain_id, int):
        raise NotaHashError("chainId must be an integer or bigint.")
    if chain_id < 0:
        raise NotaHashError("chainId must be non-negative.")

    # uint8: 1 byte for the resource type
    type_bytes = bytes([resource_type])
    # uint256: 32 bytes big-endian for chainId
    chain_id_bytes = chain_id.to_bytes(32, byteorder="big", signed=False)
    # bytes: UTF-8 encoding of identifier (no length prefix; matches encodePacked)
    identifier_bytes = identifier.encode("utf-8")

    packed = type_bytes + chain_id_bytes + identifier_bytes
    digest = keccak(packed)
    return "0x" + digest.hex()
