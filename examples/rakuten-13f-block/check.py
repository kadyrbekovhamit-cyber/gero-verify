"""Offline tests. Optionally pass the directory of complete SEC submissions."""
from pathlib import Path
from collections import Counter
from decimal import Decimal as D
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET

def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

block, history, june = map(read, ['block', 'history', 'june'])
assert len(history) == len({r['Accession'] for r in history}) == 26
assert [x['Period'] for x in history if x['Rows'] != x['UniqueRows']] == ['2026-03-31']
assert all(x['Rows'] == x['CoverRows'] and x['RowSum'] == x['CoverValue'] for x in history)
assert len(block) == len({x['CUSIP'] for x in block}) == 33
assert sum(int(r['ValueEach']) for r in block) == 21032567259
assert 49190635342 - 21032567259 == 28158068083
for i, r in enumerate(block):
    assert [int(r[k]) for k in ('MarchA', 'MarchB')] == [430 + i, 477 + i]
    v, q = int(r['ValueEach']), int(r['SharesEach'])
    assert D(r['Implied']) == D(r['2025-09-29']) == round(D(v) / q, 2)
    assert int(D(r['2025-09-29']) * q) == v
    factor = int(r['Factor'])
    assert factor == {'HDV': 5, 'SOXX': 3}.get(r['Ticker'], 1)
    assert abs(D(r['ChartSep29']) * factor - D(r['Implied'])) <= D('.005') * factor
    assert not any(D(r[d]) == D(r['Implied']) for d in
                   ['2025-12-30','2025-12-31','2026-03-30','2026-03-31'])
assert len(june) == 100
comparable = [x for x in june if x['Direction']]
assert len(comparable) == 96
flips = []
for x in comparable:
    a, b, c, d = [int(x[k]) for k in ('PriorRaw','CurrentRaw','PriorSingle','CurrentSingle')]
    assert b == d
    assert abs(100 * D(b)/a - 100 - D(x['IF_pct'])) <= D('.005')
    assert abs(100 * D(d)/c - 100 - D(x['Single_pct'])) <= D('.00005')
    assert ((b-a)*(d-c) < 0) == (x['Direction'] == 'flip')
    if x['Direction'] == 'flip':
        assert a == 2*c and c < d < a
        assert c == int(next(y for y in block if y['CUSIP'] == x['CUSIP'])['SharesEach'])
        flips.append(x['Symbol'])
assert flips == 'VTI VXUS SCHD VOO VYM SCHE USRT VWO VEA'.split()
print('26 filings, 33 price matches, 9 reversals in 96 comparisons')

def xml(f):
    raw = (Path(sys.argv[1]) / (f['Accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == f['SHA256']
    cover, table = [ET.fromstring(z.strip()) for z in re.findall(rb'<XML>(.*?)</XML>',raw,re.S)]
    rows = [tuple(sorted((a.tag.split('}')[-1], (a.text or '').strip())
                         for a in entry.iter() if not len(a))) for entry in table]
    assert len(rows) == int(f['Rows']) == int(cover.findtext('.//{*}tableEntryTotal'))
    assert len(set(rows)) == int(f['UniqueRows'])
    assert sum(int(dict(x)['value']) for x in rows) == int(f['RowSum']) == int(cover.findtext('.//{*}tableValueTotal'))
    return rows

def shares(rows):
    q = Counter()
    for row in rows:
        r = dict(row)
        if not r.get('putCall') and r['sshPrnamtType'] == 'SH':
            q[r['cusip']] += int(r['sshPrnamt'])
    return q

if len(sys.argv) > 1:
    tables = {f['Period']:xml(f) for f in history}
    march = tables['2026-03-31']
    assert march[429:462] == march[476:509]
    assert all(row in tables['2025-12-31'] for row in march[429:476])
    for r in block:
        row = march[int(r['MarchA'])-1]
        assert row == tables['2025-09-30'][int(r['SepRow'])-1] == tables['2025-12-31'][int(r['DecRow'])-1]
        z = dict(row)
        assert (z['cusip'], z['sshPrnamt'], z['value']) == (r['CUSIP'],r['SharesEach'],r['ValueEach'])
    combined, single, later = map(shares, [march, set(march), tables['2026-06-30']])
    for r in june:
        k = r['CUSIP']
        assert (combined[k],single[k],later[k]) == tuple(int(r[x]) for x in ('PriorRaw','PriorSingle','CurrentRaw'))
    print('All SEC submissions verified')
