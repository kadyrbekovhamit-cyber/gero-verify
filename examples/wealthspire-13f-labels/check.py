"""Check the quarterly panel and optionally replay all 32 SEC filings."""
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


history, pairs = map(read, ['history', 'pairs'])
assert len(history) == len({x['Accession'] for x in history}) == 32
assert all(x['Form'] == '13F-HR' for x in history)
assert len(pairs) == len({(r['Quarter'], r['CUSIP']) for r in pairs}) == 378
assert len({r['CUSIP'] for r in pairs}) == 161
assert sum(n == 3 for n in Counter(r['CUSIP'] for r in pairs).values()) == 90
for q, n, exact, value, observed in [(1, 132, 37, 6669268928, 129),
                                      (2, 123, 41, 7190618024, 121),
                                      (3, 123, 2, 7633814622, 111)]:
    panel = [r for r in pairs if int(r['Quarter']) == q]
    assert len(panel) == n
    assert sum(x['Name1'] == x['Name2'] and x['Class1'] == x['Class2'] for x in panel) == exact
    assert sum(int(x['ValueEach']) for x in panel) == value
    visible = [x for x in panel if x['The13F'] and x['Disclosery']]
    assert len(visible) == len({x['Ticker'] for x in visible}) == observed
    for x in visible:
        assert int(x['Disclosery']) == 2 * int(x['The13F']) == 2 * int(x['SharesEach'])
print('378 pairs across three quarters. 361 matched website observations.')
if len(sys.argv) == 1:
    sys.exit()

for h in history:
    raw = (Path(sys.argv[1]) / (h['Accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h['SHA256']
    cover, table = [ET.fromstring(b.strip()) for b in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    assert len(table) == int(h['Rows'])
    groups = defaultdict(list)
    for i, row in enumerate(table, 1):
        values = {t.tag.split('}')[-1]: (t.text or '').strip() for t in row.iter() if not len(t)}
        key = tuple(sorted((k, v) for k, v in values.items() if k not in ('nameOfIssuer', 'titleOfClass')))
        groups[key].append((i, values))
    repeated = [g for g in groups.values() if len(g) > 1]
    assert all(len(g) == 2 for g in repeated)
    assert len(repeated) == int(h['ExactRepeats']) + int(h['ExtraNumericMatches'])
    if not repeated:
        continue
    assert h['Period'] in ('2025-03-31', '2025-06-30', '2025-09-30')
    assert len(table) == int(cover.findtext('.//{*}tableEntryTotal'))
    assert sum(int(x.findtext('{*}value')) for x in table) == int(cover.findtext('.//{*}tableValueTotal'))
    assert sum(a == b for (_, a), (_, b) in repeated) == int(h['ExactRepeats'])
    assert len({dict(k)['cusip'] for k in groups}) == len(groups)
    seen = {r['CUSIP']: r for r in pairs if int(r['Quarter']) == int(h['Period'][5:7]) // 3}
    assert len(seen) == len(repeated)
    for (i, a), (j, b) in repeated:
        assert a['sshPrnamtType'] == 'SH' and not a.get('putCall')
        assert a['investmentDiscretion'] == 'SOLE' and not a.get('otherManager')
        assert sum(int(a[k]) for k in ('Sole', 'Shared', 'None')) == int(a['sshPrnamt'])
        r = seen[a['cusip']]
        assert [r[k] for k in ['Row1', 'Row2', 'Name1', 'Name2', 'Class1', 'Class2', 'SharesEach', 'ValueEach']] == [
            str(i), str(j), a['nameOfIssuer'], b['nameOfIssuer'], a['titleOfClass'], b['titleOfClass'], a['sshPrnamt'], a['value']]
print('Verified all 32 filings. Every field except issuer name and class text matched within each pair.')
