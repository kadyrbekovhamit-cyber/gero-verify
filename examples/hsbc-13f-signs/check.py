"""Verify the extracted data and optionally replay all SEC checks with Python 3."""
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET


def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


history, panel, display = map(read, ['history', 'changes', 'display'])
assert len(history) == len({r['accession'] for r in history}) == 135
assert sum(x['form'].endswith('/A') for x in history) == 24
assert sum(x['format'] == 'XML' for x in history) == 69
assert [x['filed'] for x in history if x['period'] == '2025-12-31'] == ['2026-03-06', '2026-03-20']
groups = Counter()
flips = Counter()
by_key = {}
for v in panel:
    k = v['CUSIP'], v['Option'], v['Type']
    assert k not in by_key
    by_key[k] = v
    a, b, c = (int(v[t]) for t in ['DecemberOriginal', 'DecemberAmendment', 'March2026'])
    x, y = c - b - a, c - b
    assert (x, y, int(x*y < 0)) == tuple(int(v[t]) for t in ['AddChange', 'ReplaceChange', 'Flip'])
    groups[k[1:]] += 1
    flips[k[1:]] += int(x*y < 0)
assert groups == {('', 'SH'): 2057, ('', 'PRN'): 23, ('Put', 'SH'): 223, ('Call', 'SH'): 192}
assert [flips[k] for k in [('', 'SH'), ('', 'PRN'), ('Put', 'SH'), ('Call', 'SH')]] == [789, 8, 0, 0]
assert len(display) == len({v['CUSIP'] for v in display}) == 21
assert sum(int(v['Warning']) for v in display) == 8
assert sum(bool(v['IFDec']) for v in display) == 19
for v in display:
    u = by_key[v['CUSIP'], '', 'SH']
    assert u['Flip'] == '1'
    assert u['DecemberAmendment'] == v['AmendedDec'] == v['DiscloseryDec'] == v['The13FDec']
    assert u['March2026'] == v['March'] == v['DiscloseryMarch'] == v['The13FMarch']
    combined = int(u['DecemberOriginal']) + int(u['DecemberAmendment'])
    assert int(v['CombinedDec']) == combined
    if v['IFDec']:
        assert int(v['IFDec']) == combined
    for k, n in [('SitePercent', combined), ('AltPercent', int(v['AmendedDec']))]:
        assert abs(float(v[k].rstrip('%')) - 100*(int(v['March'])/n - 1)) <= 0.00501
print('Verified four instrument groups and 21 observed reversals.')
if len(sys.argv) == 1:
    sys.exit()


def value(row):
    return int(dict(row)['value'])


def quantity(table):
    q = Counter()
    for row in table.elements():
        r = dict(row)
        q[r['cusip'], r.get('putCall', ''), r['sshPrnamtType']] += int(r['sshPrnamt'])
    return q


focus = {}
managers = {}
for h in history:
    raw = (Path(sys.argv[1]) / (h['accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h['sha256']
    assert h['accession'].encode() in raw[:1024]
    if h['format'] == 'legacy':
        continue
    cover, table = [ET.fromstring(b.strip()) for b in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    assert len(table) == int(h['rows'])
    assert sum(int(r.findtext('{*}value')) for r in table) == int(h['sum'])
    assert h['cover'] == cover.findtext('.//{*}tableValueTotal')
    assert h['mode'] == cover.findtext('.//{*}amendmentType', '')
    if h['period'] in ['2025-12-31', '2026-03-31']:
        assert int(h['rows']) == int(cover.findtext('.//{*}tableEntryTotal'))
        assert h['sum'] == h['cover']
        managers[h['filed']] = [(r.findtext('.//{*}sequenceNumber'), r.findtext('.//{*}name'))
                                for r in cover.findall('.//{*}otherManager2')]
        focus[h['filed']] = Counter(tuple(sorted((z.tag.split('}')[-1], (z.text or '').strip())
                                               for z in t.iter() if not len(z))) for t in table)
assert managers['2026-03-06'] == managers['2026-03-20']
assert len(managers['2026-03-06']) == 15
original, amendment, march = [focus[d] for d in ['2026-03-06', '2026-03-20', '2026-04-30']]
assert not original - amendment
assert sum(original.values()) == 11613
assert sum(value(x) for x in original.elements()) == 175931642618
delta = amendment - original
other = [dict(x) for x in delta.elements() if not dict(x).get('putCall')]
assert len(other) == 6 and all(r['sshPrnamtType'] == 'SH' for r in other)
assert sum(int(r['value']) for r in other) == 336452
assert Counter(dict(x).get('putCall', '') for x in delta.elements()) == {'Put': 329, 'Call': 350, '': 6}
a, b, c = map(quantity, [original, amendment, march])
assert b.keys() & c.keys() == by_key.keys()
for k, r in by_key.items():
    assert (a[k], b[k], c[k]) == tuple(int(r[t]) for t in ['DecemberOriginal', 'DecemberAmendment', 'March2026'])
print('All 135 submission hashes, 69 XML tables, 11,613 repeated rows and 685 additions verified.')
