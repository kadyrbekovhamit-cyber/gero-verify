"""Python 3, standard library. Run from this directory. See README.md."""
import csv
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from html import unescape
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

def load(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))

def save(name,records):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)

def legacy(b):
    def total(label):
        return int(re.search(label+rb' Total:\s*\$?([\d,]+)',b,re.I)[1].replace(b',',b''))
    rows=[]
    for line in b.splitlines():
        if b'CUSIP' in line or not re.search(rb'(?:SH|PRN)\s+',line) or not re.search(rb'\d{3}',line):
            continue
        # Fixed-width amounts sometimes touch. Prefer whitespace when available.
        m=re.search(rb'\s(\d+)\s+(\d+)\s*(SH|PRN)\s',line[57:])
        if m:
            v,q,k=m.groups()
        else:
            v,q,k=line[57:66],line[66:75],line[75:80].strip()
        assert line[48:57].isalnum() and k in [b'SH',b'PRN']
        rows.append(dict(cusip=line[48:57].decode(),value=str(int(v)),sshPrnamt=str(int(q)),sshPrnamtType=k.decode(),line=b' '.join(line.split()).decode('latin1')))
    return rows,total(b'Entry'),total(b'Value'),'NEW HOLDINGS' if re.search(rb'\[\s*X\s*\] adds new holdings',b,re.I) else 'original'

def parse(b):
    if b'<XML>' not in b:
        return legacy(b)
    cover,table=[ET.fromstring(s.strip()) for s in re.findall(rb'<XML>(.*?)</XML>',b,re.S)]
    field=lambda name:cover.findtext('.//{*}'+name)
    assert int(field('cik'))==748054
    records=[]
    for e in table:
        leaves=[(a.tag.split('}')[-1],(a.text or '').strip()) for a in e.iter() if len(a)==0]
        assert len(dict(leaves))==len(leaves)
        records.append(dict(leaves))
    return records,int(field('tableEntryTotal')),int(field('tableValueTotal')),field('amendmentType') or 'original'

def bag(rows):
    return Counter(tuple(sorted(d.items())) for d in rows)

def reconstruct(root):
    history=[]
    active=[]
    previous=None
    for h in reversed(load('sources')):
        b=(root/(h['accession']+'.txt')).read_bytes()
        rows,n,value,kind=parse(b)
        if h['period']!=previous:
            active=[]
        assert len(rows)==n and (kind=='original')==(h['form']=='13F-HR')
        assert (not active)==(kind=='original')
        total=sum(int(r['value']) for r in rows)
        old=set(r['cusip'] for r in active)
        history.append(dict(period=h['period'],filed=h['filed'],accession=h['accession'],kind=kind,
            unit='USD' if h['period']>='2022-12-31' else 'USD_thousands',
            rows=n,cover=value,row_sum=total,delta=total-value,prior_rows=len(active),
            exact_repeats=sum((bag(rows)&bag(active)).values()),
            repeated_cusips=len(old & {r['cusip'] for r in rows}),sha256=sha256(b).hexdigest()))
        if h['period']>='2026-06-30':
            name='june' if h['period']=='2026-06-30' else 'original' if kind=='original' else 'amended'
            save(name,rows)
        active=active+rows if kind=='NEW HOLDINGS' else rows
        previous=h['period']
    save('history',history)

def keyed(name):
    rows=load(name)
    index={r['cusip']:r for r in rows}
    assert len(index)==len(rows)
    return index

def observe(path):
    doc=path.read_bytes()
    text=doc.decode()
    chart=int(re.search(r'"cik":"0000748054","period":"2026-09-30","value":(\d+)',text)[1])
    save('page',[dict(url='https://www.insiderfinance.io/institutions/funds/american-century-companies-inc-748054',date='2026-12-30',chart=chart,sha256=sha256(doc).hexdigest())])
    data=[]
    amended=keyed('amended')
    lines=re.findall(r'<tr.*?</tr>',text,re.S)[1:]
    assert len(lines)==100
    for i,line in enumerate(lines,1):
        cells=[unescape(t.strip()) for t in re.sub('<[^>]*>','|',line).split('|') if t.strip()]
        symbol,kind,security,q,v,weight,label,*extra=cells
        code,=[c for c,r in amended.items() if r['nameOfIssuer']+' · '+r['titleOfClass']==security]
        assert kind=='Shares' and v[-1] in 'BM'
        scale=10**9 if v[-1]=='B' else 10**6
        data.append(dict(rank=i,symbol=symbol if symbol!=security else '',cusip=code,
            site_quantity=int(q.replace(',','')),site_value=int(Decimal(v[1:-1])*scale),
            tolerance=scale//200,site_change=extra[0].strip('%+') if extra else '',
            split=extra[2] if len(extra)>1 else ''))
    save('sample',data)

def compare():
    june,a,b=map(keyed,['june','original','amended'])
    out=[]
    for obs in load('sample'):
        c=obs['cusip']
        old=int(june[c]['sshPrnamt']) if c in june else 0
        q,n=[int(t[c]['sshPrnamt']) for t in (a,b)]
        v=sum(int(t[c]['value']) for t in (a,b))
        assert q+n==int(obs['site_quantity'])
        assert abs(v-int(obs['site_value']))<=int(obs['tolerance'])
        skip='split label' if obs['split'] else 'no site comparison' if not obs['site_change'] else 'no same June CUSIP' if not old else ''
        if not skip:
            assert june[c]['sshPrnamtType']==a[c]['sshPrnamtType']==b[c]['sshPrnamtType']=='SH'
            assert abs(100*((q+n)/old-1)-float(obs['site_change']))<=.005001
        out.append(dict(**obs,june_qty=old or '',original_qty=q,amended_qty=n,combined_value=v,
            single_change='' if skip else format(100*(n/old-1),'.2f'),exclude_reason=skip,
            opposite='' if skip else (n-old)*float(obs['site_change'])<0))
    return out

if __name__=='__main__':
    if len(sys.argv)>1:
        reconstruct(Path(sys.argv[1]))
    if len(sys.argv)>2:
        observe(Path(sys.argv[2]))
    save('comparison',compare())
