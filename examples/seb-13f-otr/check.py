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

hist, pairs, comparisons = map(read, ['history','pairs','comparisons'])
assert len(hist) == 47 and len(set(x['Period'] for x in hist)) == 44
gaps = [x for x in hist if int(x['OTRRows']) and int(x['Rows'])-int(x['CoverRows'])==int(x['OTRRows'])]
assert [x['Period'] for x in gaps] == '2024-06-30 2024-09-30 2024-12-31 2025-03-31 2025-06-30'.split()
assert [int(x['OTRRows']) for x in gaps] == [100,102,104,108,104]
assert [x for x in gaps if int(x['RowSum'])-int(x['CoverValue'])==int(x['OTRValue'])] == gaps[-1:]
assert int(gaps[-1]['OTRValue']) == 38136464
assert len(pairs) == 169 and len({z['CUSIP'] for z in pairs}) == 155
assert Counter(z['Discretion'] for z in pairs) == {'SOLE':128,'OTR':41}
assert sum(int(z['ValueEach']) for z in pairs) == 4335487678 - 2196820461
for period,n,m in [('2026-03-31',85,7),('2026-06-30',72,18)]:
    sample = [x for x in comparisons if x['Period']==period and x['Direction']]
    assert len(sample)==n and sum(x['Direction']=='flip' for x in sample)==m
    for x in sample:
        a,b,c,d = [int(x[k]) for k in ('PriorRaw','CurrentRaw','PriorSingle','CurrentSingle')]
        assert abs(100*D(b)/a - 100 - D(x['IF_pct'])) <= D('.005')
        assert abs(100*D(d)/c - 100 - D(x['Single_pct'])) <= D('.00005')
        assert ((b-a)*(d-c)<0)==(x['Direction']=='flip')
        assert x['CurrentSingle']==x['The13F_Qty']
print('47 reports, five OTR count matches, one value match, 169 pairs and 18 June reversals')
def xml(f):
    raw = (Path(sys.argv[1]) / (f['Accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == f['SHA256']
    cover, table = [ET.fromstring(z.strip()) for z in re.findall(rb'<XML>(.*?)</XML>',raw,re.S)]
    rows = [tuple(sorted((a.tag.split('}')[-1], (a.text or '').strip())
                         for a in entry.iter() if not len(a))) for entry in table]
    assert len(rows) == int(f['Rows']) and int(f['CoverRows']) == int(cover.findtext('.//{*}tableEntryTotal'))
    assert len(set(rows)) == int(f['UniqueRows'])
    assert sum(int(dict(x)['value']) for x in rows) == int(f['RowSum']) and int(f['CoverValue']) == int(cover.findtext('.//{*}tableValueTotal'))
    assert int(f['AdditionalManagers']) == int(cover.findtext('.//{*}otherIncludedManagersCount'))
    assert sum(int(dict(x)['value']) for x in set(rows)) == int(f['UniqueSum'])
    return rows

def shares(rows):
    q = Counter()
    for row in rows:
        r = dict(row)
        if not r.get('putCall') and r['sshPrnamtType'] == 'SH':
            q[r['cusip']] += int(r['sshPrnamt'])
    return q

if len(sys.argv) > 1:
    q = {}
    for f in hist:
        rows = xml(f)
        otr = [dict(r) for r in rows if dict(r)['investmentDiscretion']=='OTR']
        assert len(otr)==int(f['OTRRows']) and sum(int(r['value']) for r in otr)==int(f['OTRValue'])
        if f['Period']>='2025-12-31':
            q[f['Period']] = rows
    march=q['2026-03-31']
    assert len(march) == 346 and Counter(Counter(march).values()) == {2:169, 1:8}
    assert len({i for x in pairs for i in x['XMLRows'].split()}) == 338
    for x in pairs:
        i,j=map(int,x['XMLRows'].split())
        assert march[i-1]==march[j-1] and march.count(march[i-1])==2
        r=dict(march[i-1])
        assert (r['cusip'],r['sshPrnamt'],r['value'])==(x['CUSIP'],x['QtyEach'],x['ValueEach'])
    for x in comparisons:
        if not x['Direction']:
            continue
        p = '2025-12-31' if x['Period']=='2026-03-31' else '2026-03-31'
        for prefix,t in [('Prior',p),('Current',x['Period'])]:
            assert shares(q[t])[x['CUSIP']]==int(x[prefix+'Raw'])
            assert shares(set(q[t]))[x['CUSIP']]==int(x[prefix+'Single'])
    print('Original XML and all comparable positions checked')
