"""Rebuild from accession.txt submissions and compare to the dated observations."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
from xml.etree import ElementTree as ET
import csv
import re
import sys

def read(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))

def write(name,items):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(items[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(items)

def parse(b):
    cover,table=[ET.fromstring(x.strip()) for x in re.findall(rb'<XML>(.*?)</XML>',b,re.S)]
    def val(k):
        return cover.findtext('.//{*}'+k)
    assert val('cik').lstrip('0')=='812291'
    data=[]
    for e in table:
        leaves=[(x.tag.split('}')[-1],(x.text or '').strip()) for x in e.iter() if len(x)==0]
        assert len(dict(leaves))==len(leaves)
        data.append(dict(leaves))
    assert len(data)==int(val('tableEntryTotal'))
    assert sum(int(d['value']) for d in data)==int(val('tableValueTotal'))
    return data,val('amendmentType') or 'original',int(val('tableValueTotal'))

def reconstruct(folder):
    summary,records=[],[]
    for h in reversed(read('sources')):
        raw=(folder/(h['accession']+'.txt')).read_bytes()
        rows,kind,total=parse(raw)
        assert (kind=='original')==(h['form']=='13F-HR')
        votes=[sum(int(d[k]) for k in ('Sole','Shared','None')) for d in rows]
        summary.append(dict(period=h['period'],filed=h['filed'],accession=h['accession'],kind=kind,
            entries=len(rows),dollars=total,options=sum(bool(r.get('putCall')) for r in rows),
            voting_equals_value=sum(v==int(d['value']) for v,d in zip(votes,rows)),
            voting_equals_qty=sum(v==int(d['sshPrnamt']) for v,d in zip(votes,rows)),
            sha256=sha256(raw).hexdigest()))
        for i,d in enumerate(rows,1):
            assert d.keys() <= set('nameOfIssuer titleOfClass cusip value sshPrnamt sshPrnamtType putCall investmentDiscretion Sole Shared None'.split())
            records.append(dict(accession=h['accession'],line=i,**{k:d.get(k,'') for k in
                'nameOfIssuer titleOfClass cusip value sshPrnamt sshPrnamtType putCall investmentDiscretion Sole Shared None'.split()}))
    write('history',summary)
    write('holdings',records)

def key(d):
    return tuple((k,v) for k,v in sorted(d.items()) if k not in ('accession','line') and v)

def overlap(a,b):
    return sum((Counter(map(key,a)) & Counter(map(key,b))).values())

def tables():
    records=read('holdings')
    return [[r for r in records if r['accession']==h['accession']] for h in read('history')]

def position(t,code,side):
    a=[d for d in t if d['cusip']==code and d['putCall']==side]
    return tuple(sum(int(d[k]) for d in a) for k in ('sshPrnamt','value'))

def compare():
    t=tables()
    results=[]
    for row in read('observed'):
        a,b=t[4:6] if row['period']=='2026-06-30' else t[6:8]
        q,v=position(a,row['cusip'],row['side'])
        n,w=position(b,row['cusip'],row['side'])
        results.append(dict(**row,original_qty=q,added_qty=n,original_value=v,added_value=w,
            qty_matches_sum=int(row['site_qty'])==q+n,
            value_matches_sum=abs(v+w-int(row['site_value_rounded']))<=5000,
            equal_nonzero=q==n and q>0))
    return results

if __name__=='__main__':
    if len(sys.argv)>1:
        reconstruct(Path(sys.argv[1]))
    if Path('observed.csv').exists():
        write('comparison',compare())
