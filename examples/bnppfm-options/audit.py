"""Run in this directory with a directory of accession.txt SEC submissions."""
import collections
import csv
import hashlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

def write(name, rows):
    with open(name+'.csv','w',newline='') as out:
        w = csv.DictWriter(out,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def overlaps(q,v,n,w):
    """Closed half-dollar rounding intervals for one common unit price."""
    return 2*abs(v*n-w*q) <= n+q

def legacy(b):
    for i,line in enumerate(b.splitlines(),1):
        if b'CUSIP' in line or not re.search(rb'\b(PUT|CALL)\b',line[55:],re.I) or not re.search(rb'\d',line):
            continue
        m=re.search(rb'(-?\d+)\s+(?:(?:SH|PRN)\s+)?(?:CALL|PUT)\s+.*?\s+(\d+)\s+(\d+)\s+(\d+)\s*$',line,re.I)
        if not m:
            raise ValueError((i,line[:150]))
        q,*v=map(int,m.groups())
        yield dict(row=i,qty=q,col8=sum(v))

def parse(b,h,latest):
    xml=re.findall(rb'<XML>(.*?)</XML>',b,re.S)
    kind='original'
    if not xml:
        if h['form'].endswith('/A'):
            kind='add' if re.search(rb'\[\s*X\s*\] adds new',b,re.I) else 'restate'
        return 'text',kind,list(legacy(b))
    cover,table=[ET.fromstring(x.strip()) for x in xml]
    if h['form'].endswith('/A'):
        kind={'RESTATEMENT':'restate','NEW HOLDINGS':'add'}[cover.findtext('.//{*}amendmentType')]
    options=[]
    stock=collections.defaultdict(list)
    total=0
    for i,e in enumerate(table,1):
        f={child.tag.split('}')[-1]:(child.text or '').strip() for child in e.iter()}
        q,v=int(f['sshPrnamt']),int(f['value'])
        total+=v
        c=f['cusip']
        if not f.get('putCall'):
            if f['sshPrnamtType']=='SH' and q>0:
                stock[c].append((i,q,v))
            continue
        votes=[int(f[k]) for k in ('Sole','Shared','None')]
        options.append(dict(row=i,cusip=c,side=f['putCall'],unit=f['sshPrnamtType'],qty=q,value=v,
                            sole=votes[0],shared=votes[1],none=votes[2],col8=sum(votes)))
    if latest:
        assert len(table)==int(cover.findtext('.//{*}tableEntryTotal'))==20033
        assert total==int(cover.findtext('.//{*}tableValueTotal'))==293761491524
        for a in options:
            r,n,w=stock[a['cusip']][0] if len(stock[a['cusip']])==1 else ('','','')
            a.update(peer_row=r,peer_qty=n,peer_value=w)
        write('latest',options)
    return 'xml',kind,options

def run(root):
    history=[]
    active={}
    exceptions=[]
    for h in csv.DictReader(open('sources.csv')):
        acc=h['accession']
        period=h['period']
        b=(root/(acc+'.txt')).read_bytes()
        fmt,kind,options=parse(b,h,period=='2026-09-30')
        cnt=collections.Counter()
        for a in options:
            q,s=a['qty'],a['col8']
            tag='zero' if q==0 else 'equal' if q==s else 'hundred' if 100*q==s else 'other'
            cnt[tag]+=1
            if tag=='other':
                exceptions.append(dict(period=period,accession=acc,row_or_line=a['row'],qty=q,col8=s))
        item=dict(period=period,filed=h['filed'],accession=acc,format=fmt,kind=kind,
                  options=len(options),equal=cnt['equal'],hundred=cnt['hundred'],other=cnt['other'],
                  zero=cnt['zero'],sha256=hashlib.sha256(b).hexdigest())
        history.append(item)
    for a in sorted(history,key=lambda r:(r['filed'],r['accession'])):
        group=active.setdefault(a['period'],[])
        if a['kind']!='add':
            group.clear()
        group.append(a)
    quarters=[]
    for period,group in sorted(active.items()):
        counts={k:sum(r[k] for r in group) for k in ('options','equal','hundred','other','zero')}
        quarters.append(dict(period=period,accessions=' '.join(r['accession'] for r in group),**counts))
    write('history',history)
    write('quarters',quarters)
    write('exceptions',exceptions)

if __name__=='__main__':
    run(Path(sys.argv[1]))
