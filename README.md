# ProSI (PSI)

ProSI is an ERC-20 token on Base with a fixed supply of 21,000,000 PSI and eight decimal places.

## Verify the token

Select Base Mainnet (chain ID 8453) and compare the full contract address with the [token record on BaseScan](https://basescan.org/token/0xC5faBf7A49d05BB8f3013EC97DDb151431B73E76).

`0xC5faBf7A49d05BB8f3013EC97DDb151431B73E76`

BaseScan shows **Exact Match** for the PSI token and all four vesting contracts. See the [verified sources, deployment transactions and build instructions](contracts/README.md).

## Follow the distribution

1. Read the [whitepaper](https://prosiproject.com/whitepaper) for allocations and treasury addresses.
2. Check the [release tables](https://prosiproject.com/release-tables) for the amount eligible for withdrawal on a given date.
3. Compare the schedule with transfer records on BaseScan. Eligibility alone does not move tokens or establish circulating supply.

[Project website](https://prosiproject.com/) · [Legal information](https://prosiproject.com/legal)

## Distribution at block 72,690,419

| Allocation | Direct PSI | Scheduled PSI | Share |
|---|---:|---:|---:|
| Market & liquidity | 5,000,000 | 7,600,000 | 60% |
| Founder | 0 | 4,200,000 | 20% |
| Development | 0 | 2,100,000 | 10% |
| Advertising | 0 | 1,050,000 | 5% |
| Strategic reserve | 1,050,000 | 0 | 5% |
| **Total** | **6,050,000** | **14,950,000** | **100%** |

These are historical balances from December 20, 2026 at 01:00:59 UTC. The founder allocation has its own 24 installments. The three other vesting contracts each have 84.

See the [verification guide](docs/verification.md) and [machine-readable snapshot](data/base.json). Run `python3 scripts/check.py` from the repository root to check the figures offline.

## Copyright and licensing

© 2026 ProSI Project. All rights reserved for original documentation and branding, except where expressly licensed. See the [project copyright notice](https://prosiproject.com/legal).

The ProSI Solidity sources for the token and vesting contracts use the [MIT License](contracts/LICENSE-MIT.txt). The bundled OpenZeppelin sources retain their [own MIT notice](contracts/token/@openzeppelin/LICENSE). These software licenses do not grant permission to represent yourself as ProSI.
