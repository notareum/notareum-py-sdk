# Notareum Python SDK

Python SDK for the [Notareum Protocol](https://notareum.com): on-chain resource verification, .nota file creation and signing, validator staking, and veNOTA governance.

## Requirements

- Python 3.10+
- `web3>=6.0`
- `eth-account>=0.10`
- `eth-utils>=2.0`
- `pydantic>=2.0`

## Installation

```bash
pip install notareum
```

For development:

```bash
git clone https://github.com/notareum/notareum-py-sdk
cd notareum-py-sdk
pip install -e ".[dev]"
```

## Quick Start

```python
from web3 import Web3
from eth_account import Account
from notareum import Notareum

w3 = Web3(Web3.HTTPProvider("https://mainnet.example"))
acct = Account.from_key("0x...")

ntm = Notareum(
    provider=w3,
    contracts={
        "nota_token": "0x...",
        "ve_nota": "0x...",
        "validator_staking": "0x...",
        "nota_registry": "0x...",
        "verification_engine": "0x...",
        "slashing_manager": "0x...",
        "fee_manager": "0x...",
        "access_manager": "0x...",
    },
    account=acct,
)

# Create and sign a .nota file
nota = ntm.nota.create(
    type="address",
    chain_id=1,
    chain_name="ethereum",
    identifier="0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
)
signed = nota.sign("0x...private_key...")
print(signed.serialize())

# On-chain operations
ntm.registry.register_resource(0, 1, "0xabc...", b"\x00" * 32)
ntm.staking.stake(10_000 * 10 ** 18)
ntm.governance.lock(1_000 * 10 ** 18, 365 * 24 * 3600)
```

## Core Utilities (no provider required)

```python
from notareum.core import (
    compute_resource_id_hash,
    compute_resource_id,
    build_signing_message,
    sign_nota,
    verify_nota_signature,
    verify_signature,
    recover_signer_address,
    parse_nota,
    serialize_nota,
    validate_nota,
    is_valid_nota,
    build_nota,
    build_unsigned_nota,
    get_quorum_config,
    is_quorum_reached,
    resolve_quorum,
    min_approvals_to_pass,
    compute_staking_tier,
    ResourceType,
    VerificationLevel,
    VerificationStatus,
    StakingTier,
)

# Compute a resource ID (matches on-chain logic exactly)
resource_id = compute_resource_id_hash(ResourceType.ADDRESS, 1, "0xabc...")
# -> "0xa760cac0d20587ec77ffce2db98ce442968f109a9f19aee753247c07da2cd1c5"

# Quorum resolution
config = get_quorum_config(VerificationLevel.BASIC)
# config.quorum_size = 3, config.threshold_bps = 6700

resolved = resolve_quorum(VerificationLevel.ENHANCED, approvals=6, rejections=1)
# -> True  (6/7 = 85.7% >= 75%)

# Staking tier
tier = compute_staking_tier(50_000 * 10 ** 18)
# -> StakingTier.PROFESSIONAL
```

## .nota File Format

A `.nota` file is a signed JSON document representing a verified resource on the Notareum Protocol.

```json
{
  "chain": {
    "chainId": 1,
    "name": "ethereum"
  },
  "resource": {
    "identifier": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
  },
  "signature": {
    "address": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",
    "algorithm": "ECDSA",
    "curve": "secp256k1",
    "message": "{...}",
    "signature": "0x...",
    "timestamp": 1700000000
  },
  "type": "address",
  "verification": {
    "status": "unverified"
  },
  "version": "1.0"
}
```

### Resource Types

| String        | uint8 | Description           |
|---------------|-------|-----------------------|
| `address`     | 0     | EVM wallet address    |
| `transaction` | 1     | Transaction hash      |
| `contract`    | 2     | Smart contract        |
| `ipfs`        | 3     | IPFS CID              |
| `nft`         | 4     | NFT (contract:tokenId)|
| `metadata`    | 5     | Off-chain metadata    |

Register custom types (governance-added) via:

```python
from notareum.core import register_resource_type
register_resource_type(6, "my-custom-type")
```

## Verification Quorum

| Level         | Quorum | Threshold |
|---------------|--------|-----------|
| BASIC         | 3      | 67%       |
| ENHANCED      | 7      | 75%       |
| INSTITUTIONAL | 15     | 75%       |

## Staking Tiers

| Tier          | Min Stake (NOTA) | Daily Limit |
|---------------|------------------|-------------|
| BASIC         | 10,000           | 100         |
| PROFESSIONAL  | 50,000           | 500         |
| ENTERPRISE    | 250,000          | 2,500       |
| INSTITUTIONAL | 1,000,000        | Unlimited   |

## Running Tests

```bash
pip install -e ".[dev]"
pytest
```

## License

BUSL-1.1. See [LICENSE](LICENSE) for details.
