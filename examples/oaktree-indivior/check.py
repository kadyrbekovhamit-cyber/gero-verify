"""Reconcile the archived public extracts. Run with Python 3, no network."""
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median


def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


history = read('history')
positions = read('positions')
assert len({h['accession'] for h in history}) == 176
assert Counter(h['form'] for h in history) == {
    '13F-HR': 109, '13F-HR/A': 66, '13F-NT': 1
}
assert len(positions) == 12 and len({p['period'] for p in positions}) == 10
assert {p['accession'] for p in positions} == {
    h['accession'] for h in history if int(h['hits'])
}
assert [h['form'] for h in history if h['period'] == '2025-09-30'] == ['13F-HR']
for p in positions:
    assert int(p['shares']) == sum(int(p[k]) for k in ('sole', 'shared', 'none'))

rows = {p['accession']: (int(p['shares']), int(p['dollars'])) for p in positions}
prior, _ = rows['0000949509-25-000004']
shares, value = rows['0000949509-25-000007']
sales = read('sales')
assert len(sales) == 9
assert all('2025-09-30' < t['date'] <= '2025-11-13' for t in sales)
sold = sum(int(t['sold']) for t in sales)
# Item 5, three funds and one separately managed account. Ignore overlaps.
end = 5005808 + 2108224 + 310503 + 1320549
assert end == 8745084 and sold == 1946969
estimate = end + sold
assert estimate == value == 10692053

peers = read('peers')
assert len(peers) == len({p['CIK'] for p in peers}) == 164
assert all(int(p['CIK']) != 949509 and int(p['value']) >= 10000 for p in peers)
prices = [Decimal(p['value']) / int(p['shares']) for p in peers]
price = median(prices)
assert price == Decimal('24.11') and sum(round(v, 2) == price for v in prices) == 154
assert round(estimate * price) == shares == 257785398
assert shares - prior == 246776273 and estimate - prior == -317072
assert shares - value == 247093345

original = rows['0000949509-26-000002']
assert rows['0000949509-26-000003'] == (6984102, 212875429)
assert rows['0000949509-26-000004'] == original[::-1] == (6984102, 212875428)
print(f'{end:,} + {sold:,} = {estimate:,} shares at ${price} = ${estimate*price:,}')
print(f'Quarterly change as filed {shares-prior:+,}, inferred {estimate-prior:+,}')
