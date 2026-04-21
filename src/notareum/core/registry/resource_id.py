"""Compute the on-chain resource ID for a given resource.

Delegates to the crypto/hash module which matches the contract exactly.
"""

from __future__ import annotations

from ..crypto.hash import compute_resource_id_hash
from ..errors import NotaHashError, ResourceIdError


def compute_resource_id(
    resource_type: int,
    chain_id: int,
    identifier: str,
) -> str:
    """Compute the resource ID matching ``NotareumNotaRegistry._computeResourceId``.

    Formula::

        keccak256(abi.encodePacked(uint8(resourceType), uint256(chainId), bytes(identifier)))

    Args:
        resource_type: uint8 type ID (well-known or governance-added).
        chain_id: Chain ID as an integer.
        identifier: Resource identifier string.

    Returns:
        bytes32 hex string (0x-prefixed, lowercase).

    Raises:
        ResourceIdError: On invalid inputs or hashing failures.
    """
    if isinstance(resource_type, bool) or not isinstance(resource_type, int):
        raise ResourceIdError(
            f"Invalid resourceType: {resource_type}. Must be a uint8 (0-255)."
        )
    if resource_type < 0 or resource_type > 255:
        raise ResourceIdError(
            f"Invalid resourceType: {resource_type}. Must be a uint8 (0-255)."
        )
    if not isinstance(identifier, str) or identifier.strip() == "":
        raise ResourceIdError("identifier must be a non-empty string.")

    try:
        return compute_resource_id_hash(resource_type, chain_id, identifier)
    except NotaHashError as err:
        raise ResourceIdError(f"Failed to compute resource ID: {err}") from err
