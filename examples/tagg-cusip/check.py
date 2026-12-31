"""Replay the saved observations using Python 3 and the standard library."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).parent
def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as fd:
        return list(csv.DictReader(fd))

fund, legacy = '87283Q602', '87378P105'
history = read('history.csv')
assert Counter(r['CUSIP'] for r in history) == {fund: 323, legacy: 35}
etf = [r for r in history if r['CUSIP'] == fund]
assert len({r['Period'] for r in etf}) == 21
assert len({r['CIK'] for r in etf}) == 56
assert all('TAGLIKEME' not in r['Issuer'].replace(' ', '').upper() for r in etf)
originals, restated = defaultdict(list), defaultdict(list)
for row in etf:
    if row['Period'] == '2026-09-30':
        assert not row['Option']
        (originals if row['Form'] == '13F-HR' else restated)[row['CIK']].append(row)
assert set(restated) == {'895421', '720005'}
def signature(data):
    return sorted((r['Issuer'],r['Class'],r['Type'],r['Quantity'],r['Value']) for r in data)
pages = read('pages.csv')
assert len(pages) == len(originals) == 38
assert set(originals) == {p['CIK'] for p in pages}
assert len({p['URL'] for p in pages}) == 38
for p in pages:
    k = p['CIK']
    rows = originals[k]
    assert {r['Accession'] for r in rows} == {p['SECacc']}
    if k in restated:
        assert signature(rows) == signature(restated[k])
        assert {r['Accession'] for r in restated[k]} == {p['Restatement']}
    assert p['WebsiteName'] == 'TagLikeMe Corp' and p['WebsiteCUSIP'] == fund
    assert {r['Type'] for r in rows} == {p['SECtype']}
    assert sum(int(r['Quantity']) for r in rows) == int(p['SECquantity']) == int(p['WebsiteQuantity'])
    raw = sum(int(r['Value']) for r in rows)
    assert raw == int(p['SECrawValue'])
    assert int(p['Scale']) in (1, 1000)
    assert raw * int(p['Scale']) == int(p['DisplayedUSD'])
    if p['Evidence'] == 'Browser':
        assert p['WebsiteValue'] == '$' + format(int(p['DisplayedUSD']), ',')
totals = Counter()
for p in pages:
    totals[p['Evidence']] += int(p['DisplayedUSD'])
assert totals == {'HTML': 2459618818, 'Browser': 1453070}
print('38 matched pages. Displayed USD', format(sum(totals.values()), ','))
print('Three scaling adjustments', [p['CIK'] for p in pages if p['Scale'] == '1000'])
samples = read('timeline.csv')
assert {s['Period'] for s in samples} == {r['Period'] for r in etf} - {'2021-09-30'}
for sample in samples:
    rset = [r for r in etf if r['CIK'] == sample['CIK'] and r['Period'] == sample['Period'] and r['Form'] == '13F-HR']
    assert sample['WebsiteName'] == 'TagLikeMe Corp'
    assert any(sum(int(r['Quantity']) for r in rset if r['Type'] == t) == int(sample['Quantity']) for t in ('PRN','SH'))
print('20 quarter-end samples, 21 SEC periods including the initial zero entry')
