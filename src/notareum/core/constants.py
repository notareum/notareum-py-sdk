"""Protocol-wide constants matching the deployed Notareum contracts exactly.

Sources:
    NotareumValidatorStaking.sol
    NotareumVerificationEngine.sol
    NotareumFeeManager.sol
    NotareumSlashingManager.sol
    NotareumVeNOTA.sol
"""

# ---------------------------------------------------------------------------
# Staking tier minimums (NOTA with 18 decimals)
# ---------------------------------------------------------------------------
BASIC_MIN: int = 10_000 * 10 ** 18
PROFESSIONAL_MIN: int = 50_000 * 10 ** 18
ENTERPRISE_MIN: int = 250_000 * 10 ** 18
INSTITUTIONAL_MIN: int = 1_000_000 * 10 ** 18

# ---------------------------------------------------------------------------
# Slash rates (basis points, denominator = 10_000)
# ---------------------------------------------------------------------------
BASIC_SLASH_BPS: int = 2500  # 25%
PROFESSIONAL_SLASH_BPS: int = 3500  # 35%
ENTERPRISE_SLASH_BPS: int = 5000  # 50%
INSTITUTIONAL_SLASH_BPS: int = 7500  # 75%

# ---------------------------------------------------------------------------
# Reward multipliers (scaled x1000: 1.0x = 1000, 1.5x = 1500, etc.)
# ---------------------------------------------------------------------------
BASIC_REWARD_MUL: int = 1000
PROFESSIONAL_REWARD_MUL: int = 1500
ENTERPRISE_REWARD_MUL: int = 2500
INSTITUTIONAL_REWARD_MUL: int = 4000

# ---------------------------------------------------------------------------
# Daily verification limits
# ---------------------------------------------------------------------------
BASIC_DAILY_LIMIT: int = 100
PROFESSIONAL_DAILY_LIMIT: int = 500
ENTERPRISE_DAILY_LIMIT: int = 2500
INSTITUTIONAL_DAILY_LIMIT: int | None = None  # unlimited (type(uint256).max)

# ---------------------------------------------------------------------------
# Unbonding period
# ---------------------------------------------------------------------------
UNBONDING_PERIOD_SECONDS: int = 14 * 24 * 60 * 60  # 14 days

# ---------------------------------------------------------------------------
# Verification quorum sizes
# ---------------------------------------------------------------------------
QUORUM_BASIC: int = 3
QUORUM_ENHANCED: int = 7
QUORUM_INSTITUTIONAL: int = 15

# ---------------------------------------------------------------------------
# Approval thresholds (basis points)
# ---------------------------------------------------------------------------
THRESHOLD_BASIC: int = 6700  # 67%
THRESHOLD_ENHANCED: int = 7500  # 75%
THRESHOLD_INSTITUTIONAL: int = 7500  # 75%
BPS_DENOM: int = 10_000

# ---------------------------------------------------------------------------
# Verification fees (NOTA with 18 decimals)
# ---------------------------------------------------------------------------
FEE_BASIC: int = 100 * 10 ** 18
FEE_ENHANCED: int = 500 * 10 ** 18
FEE_INSTITUTIONAL: int = 2000 * 10 ** 18

# ---------------------------------------------------------------------------
# Rejection refund (basis points)
# ---------------------------------------------------------------------------
REJECTION_REFUND_BPS: int = 5000  # 50%

# ---------------------------------------------------------------------------
# Fee model
# ---------------------------------------------------------------------------
DEFAULT_BURN_RATE: int = 1000  # 10%
MAX_BURN_RATE: int = 5000  # 50%
DEFAULT_TREASURY_RATE: int = 2000  # 20%
MAX_TREASURY_RATE: int = 5000  # 50%

# ---------------------------------------------------------------------------
# Dispute bonds (NOTA with 18 decimals)
# ---------------------------------------------------------------------------
BOND_BASIC: int = 1_000 * 10 ** 18
BOND_ENHANCED: int = 5_000 * 10 ** 18
BOND_INSTITUTIONAL: int = 25_000 * 10 ** 18

# ---------------------------------------------------------------------------
# Reporter reward on guilty verdict (basis points)
# ---------------------------------------------------------------------------
REPORTER_REWARD_BPS: int = 1000  # 10%

# ---------------------------------------------------------------------------
# veNOTA lock parameters
# ---------------------------------------------------------------------------
VENOTA_MIN_DURATION: int = 91 * 24 * 60 * 60  # 91 days
VENOTA_MAX_DURATION: int = 1461 * 24 * 60 * 60  # 1461 days (4 years)
VENOTA_MAX_MULTIPLIER: int = 10

# ---------------------------------------------------------------------------
# NOTA token
# ---------------------------------------------------------------------------
INITIAL_SUPPLY: int = 1_000_000_000 * 10 ** 18

# ---------------------------------------------------------------------------
# .nota file format
# ---------------------------------------------------------------------------
NOTA_SCHEMA_VERSION: str = "1.0"
NOTA_MIME_TYPE: str = "application/vnd.notareum.nota+json"
NOTA_MAX_FILE_BYTES: int = 64 * 1024  # 64 KB
NOTA_MAX_METADATA_BYTES: int = 32 * 1024  # 32 KB
NOTA_SIGNATURE_PREFIX: str = "Notareum v1.0 | "
