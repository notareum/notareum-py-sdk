"""Custom error classes for the notareum core library."""


class NotaParseError(Exception):
    """Raised when a .nota file cannot be parsed."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotaValidationError(Exception):
    """Raised when a .nota file fails semantic validation."""

    def __init__(self, field: str, message: str) -> None:
        super().__init__(f"[{field}] {message}")
        self.field = field
        self.message = message


class NotaSignatureError(Exception):
    """Raised when signing or verification fails."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotaHashError(Exception):
    """Raised when resource ID hashing fails."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class QuorumError(Exception):
    """Raised for quorum logic errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class StakingError(Exception):
    """Raised for staking logic errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ResourceIdError(Exception):
    """Raised when resource ID derivation fails."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


# ---------------------------------------------------------------------------
# SDK layer errors
# ---------------------------------------------------------------------------


class SignerRequiredError(Exception):
    """Raised when a signer is required for a write operation."""

    def __init__(self, method: str) -> None:
        super().__init__(f"Signer is required for write operation: {method}")
        self.method = method


class ContractCallError(Exception):
    """Raised when a contract call fails."""

    def __init__(self, method: str, cause: object) -> None:
        msg = str(cause) if cause is not None else ""
        super().__init__(f"Contract call failed [{method}]: {msg}")
        self.contract_method = method
        self.cause = cause


class ConfigurationError(Exception):
    """Raised when an invalid SDK configuration is provided."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ResourceNotFoundError(Exception):
    """Raised when a resource is not found on chain."""

    def __init__(self, resource_id: str) -> None:
        super().__init__(f"Resource not found: {resource_id}")
        self.resource_id = resource_id
