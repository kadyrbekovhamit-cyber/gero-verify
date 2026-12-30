from pathlib import Path
from collections import Counter
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET


def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


history, q2, q3 = map(read, ['history', 'q2', 'q3'])
assert len(history) == 2
for panel, n, count, total in [(q2, 167, 167, 426417838), (q3, 176, 365, 863351464)]:
    assert len(panel) == len({(x['CUSIP'], x['Type']) for x in panel}) == n
    assert sorted(int(i) for x in panel for i in x['Rows'].split()) == list(range(1, count + 1))
    assert sum(int(v) for x in panel for v in x['Values'].split()) == total
    for x in panel:
        q, v = (list(map(int, x[k].split())) for k in ('Quantities', 'Values'))
        assert len(q) == len(v) == len(x['Rows'].split()) == int(x['N'])
        assert int(x['Sum']) == sum(q) == int(x['Disclosery'])
        assert int(x['Largest']) == max(q)
        assert int(x['The13F']) == (max(q) if x['Type'] == 'SH' else sum(q))
        if len(q) > 1:
            i = q.index(max(q))
            assert 2 * q[i] == sum(q) and 2 * v[i] == sum(v)
        if panel is q2:
            assert len(q) == 1
stocks = {x['CUSIP']: x for x in q3 if x['Type'] == 'SH'}
puts = [x for x in q3 if x['Type'] == 'Put']
assert len(stocks) == 151 and len(puts) == 25
assert Counter(int(x['N']) for x in stocks.values()) == {1: 2, 2: 149}
assert Counter(int(x['N']) for x in puts) == {1: 1, 2: 13, 3: 8, 4: 1, 5: 2}
for site, above in [('The13F', 21), ('Disclosery', 0)]:
    assert sum(int(x[site]) > int(stocks[x['CUSIP']][site]) for x in puts) == above
print('532 source rows. All 25 put sums agree. Put units exceed shares in 21 versus 0 comparisons.')
if len(sys.argv) < 2:
    sys.exit()
for h in history:
    raw = (Path(sys.argv[1]) / (h['Accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h['SHA256']
    cover, table = [ET.fromstring(b.strip()) for b in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    assert len(table) == int(h['Rows']) == int(cover.findtext('.//{*}tableEntryTotal'))
    assert sum(int(r.findtext('{*}value')) for r in table) == int(cover.findtext('.//{*}tableValueTotal'))
    for x in q2 if h['Period'] == '2026-06-30' else q3:
        for i, qty, val in zip(x['Rows'].split(), x['Quantities'].split(), x['Values'].split()):
            row = table[int(i) - 1]
            assert row.findtext('{*}cusip') == x['CUSIP']
            assert row.findtext('{*}putCall', 'SH') == x['Type']
            assert row.findtext('.//{*}sshPrnamt') == qty and row.findtext('{*}value') == val
print('Both SEC tables and cover totals verified.')
