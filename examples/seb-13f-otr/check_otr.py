"""Verify the comparison. Optionally supply the directory of EDGAR submissions."""
import csv
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent


def rows(file):
    with (HERE / file).open() as f:
        return list(csv.DictReader(f))


def values(record, keys):
    return tuple(int(record[k]) for k in keys.split())


b = rows("batches.csv")
m = rows("matches.csv")
h = rows("history.csv")
assert len({r['ArchiveSHA256'] for r in b}) == len(b) == 10
assert [sum(int(r[k]) for r in b) for k in 'Originals Tested WithOTR Matches'.split()] == [86464, 86463, 5075, 22]
assert len({r['Accession'] for r in m}) == len(m) == 22
assert len({r['CIK'] for r in m}) == 8
fields = 'Rows SummaryRows OTRRows RowSum SummaryValue OTRValue'
for r in m:
    n, count, k, total, summary, amount = values(r, fields)
    assert n - count == k > 0
    if not amount:
        assert values(r, fields) == (1, 0, 1, 0, 0, 0)
positive = {r['Accession']: r for r in m if int(r['OTRValue']) > 0}
pattern = [r for r in h if int(r['Rows']) - int(r['CoverRows']) == int(r['OTRRows']) > 0]
assert len(positive) == len(pattern) == 5
assert sum(int(r['OTRRows']) for r in pattern) == 518
assert [r['Period'] for r in pattern] == ['2024-06-30','2024-09-30','2024-12-31','2025-03-31','2025-06-30']
for r in pattern:
    x = positive[r['Accession']]
    assert int(x['CIK']) == 1534653
    assert values(x, fields) == values(r, fields.replace('Summary','Cover'))
assert [r['Period'] for r in pattern if int(r['RowSum']) - int(r['CoverValue']) == int(r['OTRValue'])] == ['2025-06-30']
for r in h[-5:]:
    assert r['Rows'] == r['CoverRows'] and r['RowSum'] == r['CoverValue'] and int(r['OTRRows']) > 0
print('22 matches, 17 single zero entries, 5 SEB counts, 1 SEB value match')

if len(sys.argv) > 1:
    root = Path(sys.argv[1])
    for x in m:
        path = root / str(int(x['CIK'])) / (x['Accession'] + '.txt')
        docs = re.findall(rb'<XML>(.*?)</XML>', path.read_bytes(), re.S)
        cover, table = [ET.fromstring(doc.strip()) for doc in docs]
        entries = [(q.findtext('{*}cusip'), q.findtext('{*}investmentDiscretion'),
                    int(q.findtext('{*}value'))) for q in table]
        other = {c for c, d, v in entries if d != 'OTR'}
        otr = [(c, v) for c, d, v in entries if d == 'OTR']
        assert values(x, fields) == (
            len(entries), int(cover.findtext('.//{*}tableEntryTotal')), len(otr),
            sum(v for c, d, v in entries), int(cover.findtext('.//{*}tableValueTotal')),
            sum(v for c, v in otr))
        if x['Accession'] == '0001534653-25-000009':
            assert len(set(c for c, d, v in entries)) == 843
            singles = [(c, v) for c, v in otr if c not in other]
            assert len(singles) == len(dict(singles)) == 6
            assert sum(v for c, v in singles) == 520812
            print('June 2025, CUSIPs only under OTR', sorted(singles))
    print('22 original submissions checked')
