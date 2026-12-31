"""Offline cross-checks. Each 13F row is numbered from one in XML order."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import csv
from statistics import median


def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


hist, positions, tables, peers = map(read, ('history', 'positions', 'tables', 'peers'))
bip, curran = '1590214', '1843867'
usfr, yall = '97717Y527', '89844T885'
assert Counter(x['cik'] for x in hist) == {bip: 15, curran: 24}
assert len(set(x['accession'] for x in hist)) == len(hist)
assert {x['form'] for x in hist} == {'13F-HR'}
assert sum(int(x['rows']) for x in hist) == 7628
assert [x['accession'] for x in hist if x['cover_value'] != x['sum_rows']] == ['0001590214-25-000007']


def price(cusip, cik, count, agree, close):
    pool = [x for x in peers if x['cusip'] == cusip]
    assert len(pool) == len({x['cik'] for x in pool}) == count
    assert all(x['cik'] != cik and int(x['usd']) >= 10000 for x in pool)
    quotes = [Decimal(x['usd']) / int(x['shares']) for x in pool]
    assert round(median(quotes), 2) == Decimal(close)
    assert sum(round(q, 2) == Decimal(close) for q in quotes) == agree
    return Decimal(close)


def test(cik, acc, candidate, cusip, close, prior_period, quarter_count):
    h, = [x for x in hist if x['accession'] == acc]
    rows = [x for x in tables if x['accession'] == acc]
    assert [int(x['row']) for x in rows] == list(range(1, int(h['rows']) + 1))
    cover = int(h['cover_value'])
    total = sum(int(x['usd']) for x in rows)
    assert total == int(h['sum_rows'])
    target = rows[candidate-1]
    assert target['cusip'] == cusip and target['type'] == 'SH' and not target['option']
    n, v = int(target['shares']), int(target['usd'])
    assert round(close * v) == n
    fixes = [int(x['row']) for x in rows if int(x['shares']) - int(x['usd']) == cover - total]
    hist_rows = [x for x in positions if x['cik'] == cik and x['cusip'] in
                 ({yall, '886364462'} if cik == curran else {usfr})]
    assert len(set(x['period'] for x in hist_rows)) == quarter_count
    assert [x['accession'] for x in hist_rows if int(x['shares']) > int(x['usd'])] == [acc]
    before = sum(int(x['shares']) for x in hist_rows if x['period'] == prior_period)
    same = [x for x in rows if x['cusip'] == cusip]
    assert all(x['type'] == 'SH' and not x['option'] for x in same)
    for x in same:
        p, = [p for p in hist_rows if p['accession'] == acc and p['row'] == x['row']]
        assert (p['shares'], p['usd']) == (x['shares'], x['usd'])
    units = sum(int(x['shares']) for x in same)
    dollars = sum(int(x['usd']) for x in same)
    gap = n - v
    if cik == bip:
        assert fixes == [408] and gap == cover - total == 14125118
        assert [int(x['row']) for x in same] == [407, 408, 415]
        assert all(round(Decimal(x['usd'])/int(x['shares']), 2) == close
                   for x in same if x != target)
        assert (units-gap, dollars+gap) == (5420485, 272487768)
        assert int(target['votes']) == n
        assert (units-before, units-gap-before) == (14070631, -54487)
    else:
        assert cover == total == 615411311 and total + gap == 695292461
        assert len(same) == 1 and int(target['votes']) == 1120925
        assert (units-before, units-gap-before) == (79661330, -219820)
    print(f"{acc}  cover {cover:,}  sum {total:,}  hypothetical sum {total+gap:,}")
    print(f"Change in units as filed {units-before:+,}  hypothetical {units-gap-before:+,}")


test(bip, '0001590214-25-000007', 408, usfr, price(usfr, bip, 504, 457, '50.27'), '2025-06-30', 15)
test(curran, '0001843867-26-000006', 128, yall, price(yall, curran, 12, 10, '42.07'), '2026-06-30', 16)
