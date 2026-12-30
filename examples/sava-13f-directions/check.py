"""Check the case offline. Supply a directory of complete SEC filings for XML verification."""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET


def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


history, rows = map(read, ['history', 'comparison'])
assert len(history) == len({h['Accession'] for h in history}) == 8
assert [int(h['Rows']) - int(h['UniqueRows']) for h in history] == [0]*6 + [64, 87]
assert [int(h['CoverValue']) - int(h['RowSum']) for h in history] == [0]*3 + [10000] + [0]*4
assert len(rows) == len({r['CUSIP'] for r in rows}) == 231
counts = Counter()
for r in rows:
    for q in ['June', 'Sept']:
        assert int(r[q+'Copies']) in [1, 2]
        assert int(r[q+'Each']) == int(r[q+'The13F'])
        assert int(r[q+'Each']) * int(r[q+'Copies']) == int(r[q+'Disclosery'])
        if r[q+'InsiderFinance']:
            assert r[q+'InsiderFinance'] == r[q+'Disclosery']
    a = int(r['SeptDisclosery']) - int(r['JuneDisclosery'])
    b = int(r['SeptThe13F']) - int(r['JuneThe13F'])
    assert a == int(r['RawChange']) == int(r['DisplayedChange'].replace(',', ''))
    assert b == int(r['SingleChange'])
    label = 'flip' if a*b < 0 else 'flat' if b == 0 and a else 'same'
    assert label == r['Direction']
    counts[label] += 1
    if label == 'flip':
        assert r['JuneInsiderFinance'] and r['SeptInsiderFinance']
assert counts == {'flip': 5, 'flat': 16, 'same': 210}
assert sum(r['JuneCopies'] != r['SeptCopies'] for r in rows) == 37
print('231 common identifiers, five sign reversals and sixteen flat comparisons.')
if len(sys.argv) == 1:
    sys.exit()

groups = {}
for h in history:
    raw = (Path(sys.argv[1]) / (h['Accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h['SHA256']
    cover, table = [ET.fromstring(b.strip()) for b in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    data = [tuple((z.tag.split('}')[-1], (z.text or '').strip())
                  for z in t.iter() if not len(z)) for t in table]
    assert len(data) == int(h['Rows']) == int(h['CoverRows']) == int(cover.findtext('.//{*}tableEntryTotal'))
    assert int(h['CoverValue']) == int(cover.findtext('.//{*}tableValueTotal'))
    assert sum(int(dict(t)['value']) for t in data) == int(h['RowSum'])
    assert len(set(data)) == int(h['UniqueRows'])
    assert sum(int(dict(t)['value']) for t in set(data)) == int(h['UniqueSum'])
    assert int(h['RowSum']) - int(h['UniqueSum']) == int(h['Difference'])
    if h in history[-2:]:
        group = defaultdict(list)
        for t in data:
            d = dict(t)
            assert (d['otherManager'], d['investmentDiscretion'], d['sshPrnamtType']) == ('1', 'DFND', 'SH')
            group[d['cusip']].append(t)
        assert len(group) == 242
        assert all(len(set(g)) == 1 and len(g) <= 2 for g in group.values())
        groups[h['Period']] = group

june, sept = groups['2026-06-30'], groups['2026-09-30']
assert june.keys() & sept.keys() == {r['CUSIP'] for r in rows}
for r in rows:
    key = r['CUSIP']
    for q, group in [('June', june), ('Sept', sept)]:
        batch = group[key]
        assert len(batch) == int(r[q+'Copies'])
        d = dict(batch[0])
        assert d['sshPrnamt'] == r[q+'Each'] and d['value'] == r[q+'ValueEach']
    if r['Direction'] != 'same':
        for k in ('figi', 'titleOfClass', 'sshPrnamtType'):
            assert dict(june[key][0]).get(k) == dict(sept[key][0]).get(k)
print('All eight SEC submissions and both 242-security tables verified.')
