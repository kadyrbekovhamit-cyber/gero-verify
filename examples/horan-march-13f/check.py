"""Compare HORAN quarterly snapshots and optionally replay seven SEC submissions."""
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

history, march, june = map(read, ['history', 'q1', 'q2'])
assert len(history) == 7
assert len({x['CUSIP'] for x in march}) == len(march) == 61
assert len({x['CUSIP'] for x in june}) == len(june) == 69
assert len({x['CUSIP'] for x in march} & {x['CUSIP'] for x in june}) == 59
assert sum(int(x['ValueEach']) for x in march) == 370687815
assert sum(int(x['ValueEach']) for x in june) == 1225055134 - 799969750 == 425085384
assert sum(x['Sole1'] != x['Sole2'] for x in june) == 12
for panel, ratio in [(march, 2), (june, 1)]:
    for x in panel:
        assert int(x['The13F']) == int(x['SharesEach'])
        assert int(x['Disclosery']) == int(x['SharesEach']) * ratio
def flips(key):
    have = [x for x in march if x[key]]
    assert len(have) == 60
    return {x['Ticker'] for x in have if int(x['The13F']) < int(x[key]) < int(x['Disclosery'])}
left, right = map(flips, ['DecemberShares', 'JuneRestatedShares'])
assert len(left) == 9 and len(right) == 39
assert left & right == {'PG', 'CTAS', 'MCD', 'VOO', 'IVV'}
print('69 June pairs, 61 March pairs. Opposite signs on 9 and 39 comparisons.')
if len(sys.argv) == 1:
    sys.exit()
tables = {}
for h in history:
    raw = (Path(sys.argv[1]) / (h['Accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h['SHA256']
    cover, table = [ET.fromstring(b.strip()) for b in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    assert len(table) == int(h['Rows']) == int(cover.findtext('.//{*}tableEntryTotal'))
    assert sum(int(x.findtext('{*}value')) for x in table) == int(cover.findtext('.//{*}tableValueTotal'))
    groups = defaultdict(list)
    for i, row in enumerate(table, 1):
        v = {t.tag.split('}')[-1]: (t.text or '').strip() for t in row.iter() if not len(t)}
        groups[v['cusip']].append((i, v))
    if h['Period'] == '2026-06-30' and h['Form'].endswith('/A'):
        assert cover.findtext('.//{*}amendmentType') == 'RESTATEMENT'
    tables[h['Period'], h['Form']] = groups
    assert max(map(len, groups.values())) <= 2
    assert sum(len(g) == 2 and g[0][1] == g[1][1] for g in groups.values()) == 0
    if not int(h['ExtraNumericMatches']):
        assert len(groups) == len(table)
dec = tables['2025-12-31', '13F-HR']
fixed = tables['2026-06-30', '13F-HR/A']
orig = tables['2026-06-30', '13F-HR']
assert set(orig) == set(fixed) and len(fixed) == 217
assert all(record[0][1] in [v for _, v in orig[k]] for k, record in fixed.items())
for period, panel in [('2026-03-31', march), ('2026-06-30', june)]:
    source = tables[period, '13F-HR']
    assert {k for k, g in source.items() if len(g) == 2} == {x['CUSIP'] for x in panel}
    for x in panel:
        k = x['CUSIP']
        (i, a), (j, b) = source[k]
        assert (i, j) == (int(x['Row1']), int(x['Row2']))
        diff = {f for f in set(a) | set(b) if a.get(f) != b.get(f)}
        allowed = {'nameOfIssuer', 'titleOfClass'}
        if panel is june:
            allowed.add('Sole')
            assert int(x['RetainedRow']) == (i if fixed[k][0][1] == a else j)
        assert diff <= allowed
        for n, v in [('1', a), ('2', b)]:
            assert v['nameOfIssuer'] == x['Name' + n] and v['titleOfClass'] == x['Class' + n]
            assert v['sshPrnamt'] == x['SharesEach'] and v['value'] == x['ValueEach']
            assert v['Sole'] == x['Sole' + n] and v['sshPrnamtType'] == 'SH' and not v.get('putCall')
        for col, t in [('DecemberShares', dec), ('JuneRestatedShares', fixed)]:
            assert x[col] == (t[k][0][1]['sshPrnamt'] if k in t else '')
print('All seven XML tables, cover totals, pair labels and retained records verified.')
