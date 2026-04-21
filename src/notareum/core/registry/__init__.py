"""Registry primitives."""

from .resource_id import compute_resource_id
from .types import ResourceInfo, ResourceType, VerificationStatus

__all__ = [
    "ResourceInfo",
    "ResourceType",
    "VerificationStatus",
    "compute_resource_id",
]
