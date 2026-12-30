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

hist,rows,panel=map(read,['history','rows','top10'])
assert len(hist)==31 and len({x['Period'] for x in hist})==27
assert len({x['Accession'] for x in hist})==31
period=[x for x in reversed(hist) if x['Period']=='2024-12-31']
assert [x['Amendment'] for x in period]==['','NEW HOLDINGS','NEW HOLDINGS']
assert [int(x['CoverValue']) for x in period]==[9051301611,905130161,905130161]
assert all(int(x['Actual'])==905130161 and int(x['Entries'])==132 for x in period)
assert len(rows)==132 and len(panel)==10
assert sum(int(x['Value']) for x in rows)==905130161
assert len(set((r['Value'],r['Shares']) for r in rows))==132
assert sum(int(x['Value']) for x in rows[:10])==372619616
assert all(int(a['Value'])>=int(b['Value']) for a,b in zip(rows,rows[1:]))
assert all(x['OriginalCUSIP']==x['Amendment1CUSIP']!=x['Amendment2CUSIP'] for x in rows)

def within(n,s):
    factor={'K':1000,'M':1000000}[s[-1]]
    return abs(D(s.lstrip('$')[:-1])-D(n)/factor)<=D('0.005')

for i,(r,p) in enumerate(zip(rows,panel),1):
    assert str(i)==r['OriginalRow']==r['Amendment2Row']==p['Row']
    assert r['Shares']==p['The13FQty'] and p['AkkruData']!=p['The13F']
    assert within(r['Shares'],p['AkkruQty']) and within(r['Value'],p['BothValue'])
print('132 different codes. Top ten total $372,619,616. Ten different ticker labels.')
if len(sys.argv)==1:
    sys.exit(0)
tables={}
for h in hist:
    raw=(Path(sys.argv[1])/(h['Accession']+'.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==h['SHA256']
    cover,table=[ET.fromstring(b.strip()) for b in re.findall(rb'<XML>(.*?)</XML>',raw,re.S)]
    data=[{z.tag.split('}')[-1]:(z.text or '').strip() for z in t.iter() if not len(z)} for t in table]
    assert len(data)==int(h['Entries'])
    assert sum(int(t['value']) for t in data)==int(h['Actual'])
    assert int(cover.findtext('.//{*}tableValueTotal'))==int(h['CoverValue'])
    assert int(cover.findtext('.//{*}tableEntryTotal'))==int(h['CoverRows'])
    assert (cover.findtext('.//{*}amendmentType') or '')==h['Amendment']
    tables[h['Accession']]=data
orig,first,second=[tables[h['Accession']] for h in period]
assert orig==first
for i,(x,y,z) in enumerate(zip(orig,second,rows),1):
    assert {k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)}=={'cusip'}
    assert (x['nameOfIssuer'],x['value'],x['sshPrnamt'])==(z['Issuer'],z['Value'],z['Shares'])
    assert (x['cusip'],y['cusip'])==(z['OriginalCUSIP'],z['Amendment2CUSIP'])
    assert str(i)==z['OriginalRow']==z['Amendment2Row']
print('Verified 31 SEC submissions. Only CUSIP changed across all 132 matched rows.')
