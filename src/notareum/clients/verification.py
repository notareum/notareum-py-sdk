"""VerificationClient: wraps the NotareumVerificationEngine contract."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..abi import NOTAREUM_VERIFICATION_ENGINE_ABI
from ..core.errors import ContractCallError
from ..core.nota.types import VerificationLevel
from ._base import BaseClient


@dataclass
class VerificationRequest:
    """A verification request record."""

    resource_id: str
    level: int
    requester: str
    fee_deposited: int
    approvals: int
    rejections: int
    resolved: bool


class VerificationClient(BaseClient):
    """Client for the on-chain NotareumVerificationEngine contract."""

    def __init__(self, address: str, provider: Any, account: Any | None = None) -> None:
        super().__init__(address, provider, NOTAREUM_VERIFICATION_ENGINE_ABI, account)

    def request_verification(
        self,
        resource_id: bytes | str,
        level: VerificationLevel | int,
    ) -> str:
        """Request verification for a resource.

        Matches ``requestVerification(bytes32 resourceId, VerificationLevel level)``.
        """
        self._require_account("request_verification")
        fn = self._contract.functions.requestVerification(resource_id, int(level))
        return self._send_tx(fn, "requestVerification")

    def submit_attestation(self, resource_id: bytes | str, approved: bool) -> str:
        """Submit an attestation. Matches ``submitAttestation(bytes32, bool)``."""
        self._require_account("submit_attestation")
        fn = self._contract.functions.submitAttestation(resource_id, approved)
        return self._send_tx(fn, "submitAttestation")

    def get_verification_request(self, request_id: int) -> VerificationRequest:
        """Get a verification request by ID."""
        try:
            r = self._contract.functions.getRequest(int(request_id)).call()
        except Exception as err:
            raise ContractCallError("getRequest", err) from err

        rid = r[0]
        rid_hex = "0x" + rid.hex() if isinstance(rid, (bytes, bytearray)) else str(rid)
        return VerificationRequest(
            resource_id=rid_hex,
            level=int(r[1]),
            requester=str(r[2]),
            fee_deposited=int(r[3]),
            approvals=int(r[4]),
            rejections=int(r[5]),
            resolved=bool(r[6]),
        )

    def get_verification_fee(self, level: VerificationLevel | int) -> int:
        """Get the fee for a verification level.

        Reads the corresponding ``FEE_BASIC`` / ``FEE_ENHANCED`` /
        ``FEE_INSTITUTIONAL`` constant on the contract.
        """
        level_int = int(level)
        try:
            if level_int == int(VerificationLevel.BASIC):
                return int(self._contract.functions.FEE_BASIC().call())
            if level_int == int(VerificationLevel.ENHANCED):
                return int(self._contract.functions.FEE_ENHANCED().call())
            return int(self._contract.functions.FEE_INSTITUTIONAL().call())
        except Exception as err:
            raise ContractCallError("getVerificationFee", err) from err
