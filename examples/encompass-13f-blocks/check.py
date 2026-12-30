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

from decimal import Decimal as D

history, positions = map(read, ['history', 'positions'])
assert len(history) == len({x['Accession'] for x in history}) == 25
assert len(positions) == len({x['CUSIP'] for x in positions}) == len({x['Symbol'] for x in positions}) == 118
total = sum(int(x['ValueEach']) for x in positions)
assert total == 338162798 and total * 2 == 676325596
for i, x in enumerate(positions, 1):
    assert i == int(x['First']) == int(x['Second']) - 118
    assert int(x['Disclosery']) == 2 * int(x['The13F'])
    weight = D(x['ValueEach']) * 100 / total
    assert weight == D(x['ValueEach']) * 200 / (2 * total)
    assert round(weight, 2) == D(x['TheWeight'].rstrip('%')) == D(x['DisWeight'].rstrip('%'))
both = [x for x in positions if x['June']]
assert len(both) == 104
assert sum(int(x['The13F']) < int(x['June']) < int(x['Disclosery']) for x in both) == 24
assert sum(x['The13F'] == x['June'] for x in both) == 18
print('118 equal weights, 118 twofold differences, 24 opposite signs.')
if len(sys.argv) == 1:
    sys.exit()
for h in history:
    raw = (Path(sys.argv[1]) / (h['Accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h['SHA256']
    cover, table = [ET.fromstring(b.strip()) for b in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    assert len(table) == int(h['Rows'])
    records = [{t.tag.split('}')[-1]: (t.text or '').strip() for t in row.iter() if not len(t)} for row in table]
    if h['Period'] < '2026-09-30':
        assert len({r['cusip'] for r in records}) == len(records)
    if h['Period'] not in ['2026-09-30', '2026-06-30']:
        continue
    assert int(cover.findtext('.//{*}tableEntryTotal')) == len(records)
    assert int(cover.findtext('.//{*}tableValueTotal')) == sum(int(r['value']) for r in records)
    assert all(r['sshPrnamtType'] == 'SH' and not r.get('putCall') for r in records)
    if h['Period'] == '2026-06-30':
        june = {r['cusip']: r['sshPrnamt'] for r in records}
        assert len(june) == 109
        assert all(june.get(x['CUSIP'], '') == x['June'] for x in positions)
    else:
        assert records[:118] == records[118:] and len(records) == 236
        for r, x in zip(records, positions):
            assert (r['cusip'], r['value'], r['sshPrnamt']) == (x['CUSIP'], x['ValueEach'], x['The13F'])
print('All 25 submissions verified, including both September blocks.')
