"""Check the published snapshot offline with Python 3."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'data/base.json').read_text())
readme = (ROOT / 'README.md').read_text()
guide = (ROOT / 'docs/verification.md').read_text()


def check(condition, message):
    if not condition:
        raise SystemExit(message)


check((data['chainId'], data['decimals'], data['block'], data['symbol']) ==
      (8453, 8, 72690419, 'PSI'), 'Wrong network, precision, block or symbol')
token = data['token']
check(token == '0xC5faBf7A49d05BB8f3013EC97DDb151431B73E76' and
      token in readme and token in guide, 'Token mismatch')
rows = data['accounts']
addresses = [token] + [r['address'] for r in rows]
check(len(rows) == 8 and len(set(a.lower() for a in addresses)) == 9 and
      all(re.fullmatch('0x[0-9A-Fa-f]{40}', a) for a in addresses), 'Address error')
expected = {
    'PSI - Market & Liquidity Treasury': ('0x209C7603131E0BA94380BfC7C8BeCa0bC292d627', 5000000, 0),
    'PSI - Development Treasury': ('0x7Fc0096966F4B7180a958321926df762c0538b34', 0, 0),
    'PSI - Advertising Treasury': ('0x3E838ab3438bB1a59daa80E8704543AF45ddB5F2', 0, 0),
    'PSI - Strategic Reserve': ('0xd1251D0F706Ef974884527F9231774A87Ec0a072', 1050000, 0),
    'Market & Liquidity Vesting': ('0x5e64602Bba8c4F07a6B8630887365eeaF51E9825', 7600000, 84),
    'Development Vesting': ('0x475C87aDaFF37e6367D97b8006424Dc905926C03', 2100000, 84),
    'Advertising Vesting': ('0xB9efAE78b364dEe1F9146111Af804F9a86C8aB5D', 1050000, 84),
    'Founder Vesting': ('0x21C533F875aD4A4aD0A5eD987706835E8e959C71', 4200000, 24),
}
for row in rows:
    role, address, amount = row['role'], row['address'], row['psi']
    check(expected.get(role) == (address, amount, row['installments']), role)
    check(f'| {role} | [`{address}`](https://basescan.org/address/{address}) | {amount:,} |' in guide, role)
direct = sum(r['psi'] for r in rows if not r['installments'])
locked = sum(r['psi'] for r in rows if r['installments'])
check((direct, locked) == (6050000, 14950000), 'Balance totals')
check(direct + locked == data['supply'] == 21000000, 'Supply mismatch')
for label in ('Market & Liquidity', 'Founder', 'Development', 'Advertising', 'Strategic Reserve'):
    selected = [r for r in rows if label in r['role']]
    a = sum(r['psi'] for r in selected if not r['installments'])
    b = sum(r['psi'] for r in selected if r['installments'])
    share, remainder = divmod((a + b) * 100, data['supply'])
    line = f'| {label.capitalize()} | {a:,} | {b:,} | {share}% |'
    check(not remainder and line in readme, label)
check(f'| **Total** | **{direct:,}** | **{locked:,}** | **100%** |' in readme, 'README totals')
print('OK: 8 accounts, 5 allocations, 21,000,000 PSI')
