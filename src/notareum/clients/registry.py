"""RegistryClient: wraps the NotareumNotaRegistry contract."""

from __future__ import annotations

from typing import Any

from ..abi import NOTAREUM_NOTA_REGISTRY_ABI
from ..core.errors import ContractCallError
from ..core.registry import ResourceInfo, compute_resource_id
from ._base import BaseClient


class RegistryClient(BaseClient):
    """Client for the on-chain NotareumNotaRegistry contract."""

    def __init__(self, address: str, provider: Any, account: Any | None = None) -> None:
        super().__init__(address, provider, NOTAREUM_NOTA_REGISTRY_ABI, account)

    def register_resource(
        self,
        resource_type: int,
        chain_id: int,
        identifier: str,
        proof_hash: bytes | str,
        alias: str = "",
    ) -> str:
        """Register a new resource.

        Matches ``register(uint8 resourceType, uint256 chainId,
        bytes identifier, bytes32 proofHash, string alias_)``.
        """
        self._require_account("register_resource")
        identifier_bytes = identifier.encode("utf-8")
        fn = self._contract.functions.register(
            resource_type,
            int(chain_id),
            identifier_bytes,
            proof_hash,
            alias,
        )
        return self._send_tx(fn, "register")

    def get_resource(self, resource_id: bytes | str) -> ResourceInfo:
        """Get resource info by ID. Matches ``getResource(bytes32)``."""
        try:
            r = self._contract.functions.getResource(resource_id).call()
        except Exception as err:
            raise ContractCallError("getResource", err) from err

        # web3.py returns a tuple; decode by field order matching the ABI.
        owner, resource_type, chain_id, identifier, alias_, verification_status, registered_at, proof_hash = (
            r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8],
        )
        identifier_str = identifier.decode("utf-8") if isinstance(identifier, (bytes, bytearray)) else str(identifier)
        proof_hash_hex = (
            "0x" + proof_hash.hex() if isinstance(proof_hash, (bytes, bytearray)) else str(proof_hash)
        )
        resource_id_hex = (
            "0x" + resource_id.hex()
            if isinstance(resource_id, (bytes, bytearray))
            else str(resource_id)
        )
        return ResourceInfo(
            resource_id=resource_id_hex,
            owner=str(owner),
            resource_type=int(resource_type),
            chain_id=int(chain_id),
            identifier=identifier_str,
            alias=str(alias_),
            verification_status=int(verification_status),
            registered_at=int(registered_at),
            proof_hash=proof_hash_hex,
        )

    def resolve_alias(self, alias: str) -> str:
        """Resolve an alias to a resourceId. Matches ``resolveAlias(string)``."""
        try:
            result = self._contract.functions.resolveAlias(alias).call()
        except Exception as err:
            raise ContractCallError("resolveAlias", err) from err
        if isinstance(result, (bytes, bytearray)):
            return "0x" + result.hex()
        return str(result)

    def revoke_resource(self, resource_id: bytes | str) -> str:
        """Revoke a resource. Matches ``revokeResource(bytes32)``."""
        self._require_account("revoke_resource")
        fn = self._contract.functions.revokeResource(resource_id)
        return self._send_tx(fn, "revokeResource")

    def compute_resource_id(
        self,
        resource_type: int,
        chain_id: int,
        identifier: str,
    ) -> str:
        """Compute the resource ID locally. No on-chain call."""
        return compute_resource_id(resource_type, chain_id, identifier)

    def add_resource_type(self, type_id: int, name: str) -> str:
        """Add a new resource type (governance). Matches ``addResourceType(uint8, string)``."""
        self._require_account("add_resource_type")
        fn = self._contract.functions.addResourceType(type_id, name)
        return self._send_tx(fn, "addResourceType")

    def remove_resource_type(self, type_id: int) -> str:
        """Remove a resource type (governance). Matches ``removeResourceType(uint8)``."""
        self._require_account("remove_resource_type")
        fn = self._contract.functions.removeResourceType(type_id)
        return self._send_tx(fn, "removeResourceType")

    def is_valid_resource_type(self, type_id: int) -> bool:
        """Check if a resource type is valid. Matches ``validResourceTypes(uint8)``."""
        try:
            return bool(self._contract.functions.validResourceTypes(type_id).call())
        except Exception as err:
            raise ContractCallError("validResourceTypes", err) from err

    def get_resource_type_name(self, type_id: int) -> str:
        """Get the name of a resource type. Matches ``resourceTypeNames(uint8)``."""
        try:
            return str(self._contract.functions.resourceTypeNames(type_id).call())
        except Exception as err:
            raise ContractCallError("resourceTypeNames", err) from err
