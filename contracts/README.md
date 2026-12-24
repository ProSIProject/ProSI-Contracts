# ProSI contracts on Base (8453)

These five deployments use three builds. The token sources include all five imported OpenZeppelin files from the BaseScan submission. The vesting sources come from the project release and its market revision. Safe treasury accounts are third-party infrastructure outside this source set.

| Deployment | Source | BaseScan | Creation transaction |
|---|---|---|---|
| PSI | [Solidity](token/ProSI.sol) | [Exact Match](https://basescan.org/address/0xC5faBf7A49d05BB8f3013EC97DDb151431B73E76#code) | [Input](https://basescan.org/tx/0x7fdb18966fc97fda5c2f1f2fc23ea77adbb2bcf75abf389c504ce0a9ab410fe6) |
| Market and liquidity | [Solidity](market/ProSIVestingMarket.sol) | [Exact Match](https://basescan.org/address/0x5e64602Bba8c4F07a6B8630887365eeaF51E9825#code) | [Input](https://basescan.org/tx/0x60d5d6633a346e30bc367373e802bdbe8b2579d02215e4483a59122cd228688a) |
| Development | [Solidity](vesting/src/ProSIVesting.sol) | [Exact Match](https://basescan.org/address/0x475C87aDaFF37e6367D97b8006424Dc905926C03#code) | [Input](https://basescan.org/tx/0x25b83912d5d55aead30718289d1f107b69349a29c3490b0e89c34566c8ce8454) |
| Advertising | [Solidity](vesting/src/ProSIVesting.sol) | [Exact Match](https://basescan.org/address/0xB9efAE78b364dEe1F9146111Af804F9a86C8aB5D#code) | [Input](https://basescan.org/tx/0xa9d553036f9c531aa4e47bbfa6c5b7cb8efdaae6197c020d26525c7668e8b606) |
| Founder | [Solidity](vesting/src/ProSIVesting.sol) | [Exact Match](https://basescan.org/address/0x21C533F875aD4A4aD0A5eD987706835E8e959C71#code) | [Input](https://basescan.org/tx/0x318e74966c6ab614695d2e01bdeb807c70c4720201e07c1bdcd17cadbcf90c58) |

On December 24, 2026, we checked all five BaseScan records. Each displayed **Source Code Verified (Exact Match)**. The published Solidity files matched the files in this repository byte for byte. Local recompilation matched all five creation inputs and deployed runtimes, including compiler metadata and constructor-set immutables. Each lock's argument digest matched the project schedule record. This check does not assess contract safety or current balances.

The market instance allows anyone to trigger claimAll for matured amounts payable to its fixed beneficiary. Partial claims require the beneficiary. The other three instances restrict both claim methods to their respective beneficiaries.

## Reproduce

Use Python 3.9+ and native Solidity 0.8.34+commit.80d5c536 on PATH. From the repository root run:

    python3 contracts/check.py

This checks the recorded BaseScan links and labels for consistency and compares creation bytecode against [SHA-256 records](deployments.json) offline. Each build uses its own settings.json and relative source names. Keep line endings intact. The two vesting sources both define ProSIVesting and must be compiled separately.

For a full comparison, copy the raw creation transaction input and deployed runtime from each linked pair into a separate directory as plain hex. Name the files with the exact address from deployments.json followed by .input and .runtime respectively. Include the constructor arguments in the input. Run:

    python3 contracts/check.py /path/to/hex-directory

The script checks the full transaction input, constructor arguments and deployed code. It fills the compiler's immutable slots from the constructor data before comparing every runtime byte. Digests cover binary bytes, excluding the hexadecimal prefix. No wallet or network access is required by the script.
