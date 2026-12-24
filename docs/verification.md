# Verify the PSI distribution

Use pages 4 and 12 of the [foundational whitepaper](https://prosiproject.com/whitepaper) for the token specification and funding receipts. The reference point is [Base block 72,690,419](https://basescan.org/block/72690419). Current account balances may differ.

| Account | Address on BaseScan | PSI |
|---|---|---:|
| PSI - Market & Liquidity Treasury | [`0x209C7603131E0BA94380BfC7C8BeCa0bC292d627`](https://basescan.org/address/0x209C7603131E0BA94380BfC7C8BeCa0bC292d627) | 5,000,000 |
| PSI - Development Treasury | [`0x7Fc0096966F4B7180a958321926df762c0538b34`](https://basescan.org/address/0x7Fc0096966F4B7180a958321926df762c0538b34) | 0 |
| PSI - Advertising Treasury | [`0x3E838ab3438bB1a59daa80E8704543AF45ddB5F2`](https://basescan.org/address/0x3E838ab3438bB1a59daa80E8704543AF45ddB5F2) | 0 |
| PSI - Strategic Reserve | [`0xd1251D0F706Ef974884527F9231774A87Ec0a072`](https://basescan.org/address/0xd1251D0F706Ef974884527F9231774A87Ec0a072) | 1,050,000 |
| Market & Liquidity Vesting | [`0x5e64602Bba8c4F07a6B8630887365eeaF51E9825`](https://basescan.org/address/0x5e64602Bba8c4F07a6B8630887365eeaF51E9825) | 7,600,000 |
| Development Vesting | [`0x475C87aDaFF37e6367D97b8006424Dc905926C03`](https://basescan.org/address/0x475C87aDaFF37e6367D97b8006424Dc905926C03) | 2,100,000 |
| Advertising Vesting | [`0xB9efAE78b364dEe1F9146111Af804F9a86C8aB5D`](https://basescan.org/address/0xB9efAE78b364dEe1F9146111Af804F9a86C8aB5D) | 1,050,000 |
| Founder Vesting | [`0x21C533F875aD4A4aD0A5eD987706835E8e959C71`](https://basescan.org/address/0x21C533F875aD4A4aD0A5eD987706835E8e959C71) | 4,200,000 |

## Reproduce the checks

1. Confirm chain ID 8453 and the full [token contract](https://basescan.org/token/0xC5faBf7A49d05BB8f3013EC97DDb151431B73E76#code) before comparing balances.
2. With a Base archive node, read ERC-20 `totalSupply()` and `balanceOf(address)` for each row at block 72690419. Divide raw amounts by 100,000,000 to obtain PSI. Use integer units for comparisons.
3. Compare each row with [base.json](../data/base.json). The market treasury received two transfers of 1 and 4,999,999 PSI. The development and advertising allocations were held entirely in vesting contracts.
4. Check funding receipts separately. A signature threshold or an eligible installment alone does not prove that a transfer occurred.

The local test checks the recorded data and README arithmetic. It makes no network calls. No wallet, signature or payment is needed. Do not send funds to the listed addresses.
