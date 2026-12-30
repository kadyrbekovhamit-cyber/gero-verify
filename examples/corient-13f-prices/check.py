"""Test the published panel. Pass a directory of complete SEC filings for XML checks."""
from pathlib import Path
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET


def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


hist, data = map(read, ['history', 'medians'])
assert len(hist) == len({x['Accession'] for x in hist}) == 20
assert len(data) == len({x['CUSIP'] for x in data}) == 309
near = []
for r in data:
    a, b = [int(r[k+'Amount'])/int(r[k+'Shares']) for k in ['Original', 'Amendment']]
    m = float(r['Median'])
    assert max(a/b, b/a) >= 2
    assert int(r['Peers']) >= 37
    assert abs(a/m - 1) > 0.4
    assert abs(float(r['OriginalVsMedian']) - a/m) < 1e-9
    assert abs(float(r['AmendmentVsMedian']) - b/m) < 1e-9
    if abs(b/m - 1) <= .02:
        near.append(r)
assert len(near) == 306
assert sum(int(x['OriginalAmount']) for x in near) == 17646095195
assert {r['CUSIP'] for r in data if r not in near} == {'05965X109', '33739E108', '76954A103'}
print('Verified 309 distinct codes, 306 within 2% of the peer median on amendment.')
if len(sys.argv) == 1:
    sys.exit()

versions = {}
for h in hist:
    raw = (Path(sys.argv[1]) / (h['Accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h['SHA256']
    cover, table = [ET.fromstring(b.strip()) for b in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    entries = [{z.tag.split('}')[-1]: (z.text or '').strip() for z in t.iter() if not len(z)} for t in table]
    assert len(entries) == int(h['Rows'])
    assert sum(int(e['value']) for e in entries) == int(h['Total'])
    if h['Period'] == '2025-12-31':
        assert int(h['Rows']) == int(cover.findtext('.//{*}tableEntryTotal'))
        assert int(h['Total']) == int(cover.findtext('.//{*}tableValueTotal'))
        versions[cover.findtext('.//{*}amendmentType', 'original')] = entries

assert set(versions) == {'NEW HOLDINGS', 'original'}
old, new = versions['original'], versions['NEW HOLDINGS']
assert len(old) == 5244
revised = {r['cusip']: r for r in new}
assert len(new) == len(revised) == 2642
assert all(not x.get('putCall') and x['sshPrnamtType'] == 'SH' for x in new)
picked = {}
for i, r in enumerate(old, 1):
    if r.get('putCall') or r['sshPrnamtType'] != 'SH' or r['cusip'] not in revised:
        continue
    s = revised[r['cusip']]
    x, y, z, w = map(int, (r['value'], r['sshPrnamt'], s['value'], s['sshPrnamt']))
    if min(x, y, z, w) > 0 and max(x*w, z*y) >= 2*min(x*w, z*y):
        picked[i] = (r['cusip'], x, y, z, w)
assert picked == {int(r['Row']): (r['CUSIP'], int(r['OriginalAmount']), int(r['OriginalShares']),
                                 int(r['AmendmentAmount']), int(r['AmendmentShares'])) for r in data}
apple = [r for r in old+new if r['cusip'] == '037833100' and not r.get('putCall')]
assert sum(int(r['sshPrnamt']) for r in apple) == 41212815
assert sum(int(r['value']) for r in apple) == 5669590176
print('Verified all 20 SEC tables, both December covers, the full selection and combined Apple count.')
