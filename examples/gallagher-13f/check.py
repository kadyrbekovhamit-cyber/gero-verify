"""Offline checks for the Gallagher 13F example. Use python3 without -O."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

def read(name):
    with Path(__file__).with_name(name+'.csv').open() as f:
        return list(csv.DictReader(f))

def run():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    hist=read('history')
    tables=defaultdict(list)
    for r in read('rows'):
        tables[r['accession']].append(r)
    assert Counter(h['form'] for h in hist)=={'13F-HR':52,'13F-HR/A':3,'13F-NT':10}
    assert len({h['period'] for h in hist})==62
    assert len(tables)==55 and sum(map(len,tables.values()))==4429
    assert [h['period'] for h in hist if h['form'].endswith('/A')]==['2015-06-30','2017-12-31','2022-12-31']
    for h in hist:
        if h['form']=='13F-NT':
            continue
        t=tables[h['accession']]
        assert len(t)==int(h['rows'])
        assert sum(int(r['value_raw']) for r in t)==int(h['sum_raw'])
        assert abs(int(h['cover_raw'])-int(h['sum_raw']))<=1
        assert int(h['cover_rows'])==(0 if h['period']=='2022-09-30' else len(t))
    mar='0001527781-26-000002'
    jun='0001085146-25-005267'
    peers={(x['accession'],x['row']):x for x in read('peers')}
    def low(acc):
        return {r['cusip']:r for r in tables[acc] if int(r['value_raw'])<int(r['shares'])}
    def err(acc,r):
        p=peers[acc,r['row']]
        assert p['cusip']==r['cusip']
        return abs(int(r['shares'])/int(r['value_raw'])/float(p['median'])-1)
    a,b=low(mar),low(jun)
    assert len(a)==len(b)==26 and len(a.keys()&b.keys())==25
    assert all(err(jun,x)>1e-6 for x in b.values())
    assert not any(r['cusip'] in a for h in hist if h['period']<'2023' for r in tables.get(h['accession'],[]))
    t=tables[mar]
    assert Counter(x['discretion'] for x in t)=={'DFND':32,'SOLE':330}
    assert all(x['votes']==x['shares'] for x in t)
    assert len([x for x in t if int(x['value_raw'])<int(x['shares'])])==26
    checks=read('comparison')
    assert len(checks)==26 and {x['cusip'] for x in checks}==set(a)
    for x in checks:
        c=x['cusip']
        r=a[c]
        p=peers[mar,r['row']]
        assert r['discretion']=='DFND' and r['row']==x['row']
        assert r['shares']==x['shares']==x['sole_vote'] and r['value_raw']==x['value']
        assert x['managers']==p['filers'] and x['median']==p['median']
        assert int(p['filers'])>=40 and err(mar,r)<1e-6
        for k,i in zip(['dec','mar','jun','sep'],'1256'):
            assert int(x[k])==sum(int(y['shares']) for y in tables[mar[:-1]+i] if y['cusip']==c)
    assert [x['ticker'] for x in checks if x['flag']=='0']==['FPE','IGLB','QUAL']
    assert sum(int(x['flag']) for x in checks)==23
    assert sum(int(x['value']) for x in checks if x['flag']=='1')==5587746
    value=sum(int(x['value']) for x in checks)
    qty=sum(int(x['shares']) for x in checks)
    total=sum(int(x['value_raw']) for x in t)
    assert (total,value,qty,total-value+qty)==(2575796341,7095842,486080583,3054781082)
    vti=a['922908769']
    assert sum(int(x['shares']) for x in t if x['cusip']==vti['cusip'] and x!=vti)==4506
    assert 4506+int(vti['shares'])==153056541 and 4506+int(vti['value_raw'])==481586
    print('PASS. 65 filings, 4,429 rows, 26 March matches. Max relative error',max(err(mar,x) for x in a.values()))

if __name__=='__main__':
    run()
