"""Notareum contract ABIs loaded from JSON."""

from __future__ import annotations

import json
from functools import lru_cache
from importlib.resources import files
from typing import Any


_ABI_NAMES: dict[str, str] = {
    "access_manager": "NotareumAccessManager.json",
    "fee_manager": "NotareumFeeManager.json",
    "nota_token": "NotareumNOTAToken.json",
    "nota_registry": "NotareumNotaRegistry.json",
    "slashing_manager": "NotareumSlashingManager.json",
    "validator_staking": "NotareumValidatorStaking.json",
    "ve_nota": "NotareumVeNOTA.json",
    "verification_engine": "NotareumVerificationEngine.json",
}


@lru_cache(maxsize=None)
def load_abi(name: str) -> list[dict[str, Any]]:
    """Load an ABI by logical name.

    Args:
        name: Logical contract name (e.g. ``"nota_registry"``).

    Returns:
        The ABI as a list of dicts.
    """
    filename = _ABI_NAMES.get(name)
    if filename is None:
        raise KeyError(f"Unknown ABI: {name}")
    resource = files(__name__).joinpath(filename)
    with resource.open("r", encoding="utf-8") as fh:
        return json.load(fh)


NOTAREUM_NOTA_REGISTRY_ABI = load_abi("nota_registry")
NOTAREUM_VERIFICATION_ENGINE_ABI = load_abi("verification_engine")
NOTAREUM_VALIDATOR_STAKING_ABI = load_abi("validator_staking")
NOTAREUM_SLASHING_MANAGER_ABI = load_abi("slashing_manager")
NOTAREUM_FEE_MANAGER_ABI = load_abi("fee_manager")
NOTAREUM_NOTA_TOKEN_ABI = load_abi("nota_token")
NOTAREUM_VE_NOTA_ABI = load_abi("ve_nota")
NOTAREUM_ACCESS_MANAGER_ABI = load_abi("access_manager")


__all__ = [
    "NOTAREUM_ACCESS_MANAGER_ABI",
    "NOTAREUM_FEE_MANAGER_ABI",
    "NOTAREUM_NOTA_REGISTRY_ABI",
    "NOTAREUM_NOTA_TOKEN_ABI",
    "NOTAREUM_SLASHING_MANAGER_ABI",
    "NOTAREUM_VALIDATOR_STAKING_ABI",
    "NOTAREUM_VE_NOTA_ABI",
    "NOTAREUM_VERIFICATION_ENGINE_ABI",
    "load_abi",
]
