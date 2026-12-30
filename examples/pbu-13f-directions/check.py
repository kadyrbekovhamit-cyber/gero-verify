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

history, dup, comp = map(read, ['history','duplicates','comparisons'])
assert len(history) == 6 and len({x['Period'] for x in history}) == 4
assert all(x['Rows'] == x['CoverRows'] and x['RowSum'] == x['CoverValue'] for x in history)
june = [x for x in dup if x['Period']=='2026-06-30']
assert len(june) == len(set(x['CUSIP'] for x in june)) == 8
assert sum(int(x['ValueEach']) for x in june) == 4422202755 - 3956209192 == 465993563
flips = []
for date, n in [('2026-06-30',97),('2026-09-30',98)]:
    panel = [x for x in comp if x['Period'] == date]
    sample = [x for x in panel if x['Direction']]
    assert len(panel) == 100 and len(sample) == n
    changed = set()
    for x in sample:
        a,b,c,d = [int(x[k]) for k in ('PriorRaw','CurrentRaw','PriorSingle','CurrentSingle')]
        assert abs(100 * D(b)/a - 100 - D(x['IF_pct'])) <= D('.005')
        assert abs(100 * D(d)/c - 100 - D(x['Single_pct'])) <= D('.00005')
        assert ((b-a)*(d-c) < 0) == (x['Direction'] == 'flip')
        if x['Direction'] == 'flip':
            changed.add(x['Symbol'])
    for row in june:
        x, = [e for e in sample if e['CUSIP']==row['CUSIP']]
        field = 'Current' if date=='2026-06-30' else 'Prior'
        assert int(x[field+'Raw']) == 2 * int(x[field+'Single']) == 2 * int(row['QtyEach'])
        assert x['CurrentSingle'] == x['The13F_Qty']
    flips.append(changed)
assert flips == [set('MSFT GOOG V GE'.split()),set('MSFT V GE SCHW FERG MELI'.split())]
assert flips[0] & flips[1] == {'MSFT','V','GE'}
print('8 pairs, 4 and 6 reversals, 3 tickers in both quarters')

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
    tables = {}
    for f in history:
        acc = f['Accession']
        rows = tables[acc[-2:]] = xml(f)
        assert sum(int(dict(x)['value']) for x in set(rows)) == int(f['UniqueSum'])
        for x in (d for d in dup if d['Accession']==acc):
            i,j = map(int,x['XMLRows'].split())
            assert rows[i-1] == rows[j-1] and rows.count(rows[i-1]) == 2
            r = dict(rows[i-1])
            assert (r['cusip'],r['sshPrnamt'],r['value']) == (x['CUSIP'],x['QtyEach'],x['ValueEach'])
        if len(sys.argv) > 2:
            keys = 'nameOfIssuer titleOfClass cusip figi value sshPrnamt sshPrnamtType putCall investmentDiscretion otherManager Sole Shared None'.split()
            with (Path(sys.argv[2]) / (acc + '.tsv')).open() as t:
                reader = csv.reader(t, delimiter='\t')
                next(reader)
                assert Counter(tuple(z[2:]) for z in reader) == Counter(
                    tuple(dict(row).get(k,'') for k in keys) for row in rows)
    assert shares(tables['06']) == shares(tables['08'])
    for x in comp:
        if not x['Direction']:
            continue
        prior, current = ('08','10') if x['Period']=='2026-06-30' else ('10','13')
        for prefix, k in [('Prior',prior),('Current',current)]:
            assert shares(tables[k])[x['CUSIP']] == int(x[prefix+'Raw'])
            assert shares(set(tables[k]))[x['CUSIP']] == int(x[prefix+'Single'])
    print('Verified originals and restatements against the six complete SEC submissions')
