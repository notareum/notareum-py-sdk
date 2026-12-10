# Notareum Python SDK

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](./pyproject.toml)
[![Protocol](https://img.shields.io/badge/protocol-v1.0-blue)](https://github.com/notareum/protocol/tree/main/v1.0)

The official Python SDK for the [Notareum Protocol](https://notareum.com): create, sign, and validate `.nota` files, and call the registry, verification, staking, and governance contracts through [web3.py](https://web3py.readthedocs.io).

> **This SDK implements protocol v1.0.** In v1.0 a `.nota` file is a signed JSON document. Protocol v1.1, where a file is a binary container created by minting it through the registry, is not supported here yet: this SDK cannot read v1.1 files or call the v1.1 contracts. For v1.1, use the [TypeScript SDK](https://github.com/notareum/notareum-ts-sdk).

## Installation

Requires Python 3.10 or newer.

The package is not on PyPI yet. Install it from this repository:

```bash
pip install git+https://github.com/notareum/notareum-py-sdk.git
```

That pulls in `web3`, `eth-account`, `eth-utils`, and `pydantic`.

## Quick start

```python
from eth_account import Account
from web3 import Web3

from notareum import Notareum

w3 = Web3(Web3.HTTPProvider("https://your-rpc-endpoint"))
account = Account.from_key("0x...")

ntm = Notareum(
    provider=w3,
    account=account,  # omit for read-only use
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
)

# Create and sign a .nota file. No network needed.
signed = ntm.nota.create(
    type="address",
    chain_id=1,
    chain_name="ethereum",
    identifier="0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
    name="Treasury",
).sign("0x...private key...")

with open("treasury.nota", "w") as f:
    f.write(signed.serialize())

# On-chain calls return the transaction hash.
ntm.staking.stake(10_000 * 10**18)
ntm.governance.lock(1_000 * 10**18, 365 * 24 * 3600)
```

## Reading a file someone sent you

```python
from notareum.core import parse_nota, verify_nota_signature

with open("treasury.nota") as f:
    nota = parse_nota(f.read())  # raises NotaParseError or NotaValidationError

if not verify_nota_signature(nota):
    raise ValueError("The signature does not match the file.")

print(nota["resource"]["identifier"], "on", nota["chain"]["name"])
```

A valid signature shows who signed the file. It does not show that the resource is verified: the `verification` block inside a v1.0 file is whatever its author wrote. Read the status from the registry with `ntm.registry.get_resource(resource_id)`.

## Sub-clients

| Client | Methods |
| --- | --- |
| `ntm.nota` | `create`, `parse`, `validate`, `is_valid`, `serialize`. `create` returns a builder with `sign`, `validate`, `build`, and `serialize`. |
| `ntm.registry` | `register_resource`, `get_resource`, `resolve_alias`, `revoke_resource`, `compute_resource_id`, resource type queries. |
| `ntm.verification` | `request_verification`, `submit_attestation`, `get_verification_request`, `get_verification_fee`. |
| `ntm.staking` | `stake`, `unstake`, `claim_stake`, `get_validator_info`, `get_tier`, `get_daily_verifications_remaining`, `get_tier_threshold`. |
| `ntm.governance` | `lock`, `extend_lock`, `unlock`, `get_voting_power`, `get_lock`, `get_total_supply`. |
| `ntm.fee` | `get_verification_fee`, `get_alias_fee`, `get_dispute_bond`, `get_fee_config`. |

Write methods need an `account` and raise `SignerRequiredError` without one.

## Core utilities

Everything under `notareum.core` works offline, with no provider.

```python
from notareum.core import (
    ResourceType,
    VerificationLevel,
    compute_resource_id_hash,
    compute_staking_tier,
    get_quorum_config,
    resolve_quorum,
)

# The resource ID, computed exactly as the registry computes it.
resource_id = compute_resource_id_hash(ResourceType.ADDRESS, 1, "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045")

config = get_quorum_config(VerificationLevel.BASIC)
# QuorumConfig(quorum_size=3, threshold_bps=6700)

resolve_quorum(VerificationLevel.ENHANCED, approvals=6, rejections=1)
# True: 6 of 7 is 85.7%, above the 75% threshold

compute_staking_tier(50_000 * 10**18)
# StakingTier.PROFESSIONAL
```

Also exported: `build_nota`, `build_unsigned_nota`, `build_signing_message`, `sign_nota`, `recover_signer_address`, `validate_nota`, `is_valid_nota`, `serialize_nota`, `is_quorum_reached`, `min_approvals_to_pass`, and the protocol's constants and error types.

## The v1.0 `.nota` file

A signed JSON document:

```json
{
  "version": "1.0",
  "type": "address",
  "chain": { "chainId": 1, "name": "ethereum" },
  "resource": { "identifier": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045" },
  "verification": { "status": "unverified" },
  "signature": {
    "address": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",
    "algorithm": "ECDSA",
    "curve": "secp256k1",
    "message": "{...}",
    "signature": "0x...",
    "timestamp": 1700000000
  }
}
```

### Resource types

| Type | ID | Describes |
| --- | --- | --- |
| `address` | 0 | A wallet address |
| `transaction` | 1 | A transaction hash |
| `contract` | 2 | A smart contract |
| `ipfs` | 3 | An IPFS CID |
| `nft` | 4 | An NFT, as `contract:tokenId` |
| `metadata` | 5 | Off-chain metadata |

Governance can add types. To use one locally:

```python
from notareum.core import register_resource_type

register_resource_type(6, "my-custom-type")
```

### Verification levels

| Level | Quorum | Approval threshold |
| --- | --- | --- |
| `BASIC` | 3 validators | 67% |
| `ENHANCED` | 7 validators | 75% |
| `INSTITUTIONAL` | 15 validators | 75% |

### Staking tiers

| Tier | Minimum stake | Daily limit |
| --- | --- | --- |
| `BASIC` | 10,000 NOTA | 100 |
| `PROFESSIONAL` | 50,000 NOTA | 500 |
| `ENTERPRISE` | 250,000 NOTA | 2,500 |
| `INSTITUTIONAL` | 1,000,000 NOTA | Unlimited |

## Development

```bash
git clone https://github.com/notareum/notareum-py-sdk.git
cd notareum-py-sdk
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

```
src/notareum/
├── __init__.py   Notareum, the unified entry point
├── clients/      One client per contract, plus the .nota file client
├── core/         Offline primitives: nota, crypto, registry, verification, staking
├── abi/          Bundled contract ABIs
└── types.py
```

## Companion SDKs

- **TypeScript:** [`@notareum/sdk`](https://github.com/notareum/notareum-ts-sdk), protocol v1.1
- **Rust:** [`notareum-rs-sdk`](https://github.com/notareum/notareum-rs-sdk), protocol v1.0

## Links

- Website: <https://notareum.com>
- Docs: <https://docs.notareum.com>
- Protocol spec: <https://github.com/notareum/protocol>
- Issues: <https://github.com/notareum/notareum-py-sdk/issues>

To report a vulnerability, email **security@notareum.com** instead of opening an issue.

## License

[MIT](./LICENSE) © Notareum Labs
