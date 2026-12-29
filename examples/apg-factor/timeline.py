"""Replay APG's published rows and fixed control panel across all 84 submissions."""
from pathlib import Path
import csv, re, hashlib, sys, statistics, xml.etree.ElementTree as ET
from decimal import Decimal as D, ROUND_HALF_UP
ROOT=Path(__file__).resolve().parent

def rows(raw):
    parts=re.findall(rb'<XML>(.*?)</XML>',raw,re.S)
    if parts:
        cover,table=[ET.fromstring(p.strip()) for p in parts]
        def h(k):
            return cover.findtext('.//{*}'+k) or ''
        values=[]
        for line in table:
            def g(k):
                return (line.findtext('.//{*}'+k) or '').strip()
            values.append((g('cusip'),int(g('sshPrnamt')),int(g('value')),g('putCall') or g('sshPrnamtType')))
        return h('amendmentType'),int(h('tableEntryTotal')),int(h('tableValueTotal')),values
    text=raw.decode('latin1')
    def get(k):
        return int(re.search(k+r' Total:\s*\$?([\d,]+)',text,re.I)[1].replace(',',''))
    matched=re.findall(r'\b([A-Z0-9]{9})\s+([0-9,]+)\s+([0-9,]+)\s+(SH|PRN)\b',text,re.I)
    # Some fixed-width PRN amounts fill all nine columns immediately after value.
    matched+=re.findall(r'\b([A-Z0-9]{9})\s+([0-9]{5,7})([0-9]{9})\s+(PRN)\b',text,re.I)
    values=[(c,int(n.replace(',','')),int(v.replace(',','')),t.upper()) for c,v,n,t in matched]
    return ('NEW HOLDINGS' if re.search(r'\[\s*x\s*\] adds new',text,re.I) else ''),get('Entry'),get('Value'),values

def summarize(data):
    return len(data),sum(r[2] for r in data)

def compare(history,panel):
    assert len(panel)==910
    assert all(r['cover_rows']==r['rows'] and r['cover_sum']==r['sum'] for r in history)
    assert sum(int(r['rows']) for r in history)==61345
    periods=[x for x in history if x['form']=='13F-HR' and x['period']>='2017-12-31']
    excluded=[x['period'] for x in periods if abs(D(x['median_ratio'])-D(x['ecb_usd_per_eur']))>=D('0.01')]
    assert len(periods)==36 and excluded==['2020-03-31','2022-12-31','2023-09-30']
    for a,k,count,exact in [('0001323255-16-000030',1,12,11),('0001434819-23-000002',1000,12,12),
                            ('0001434819-26-000009',D('1.13585'),11,11)]:
        items=[x for x in panel if x['accession']==a]
        amounts=[D(x['close'])*int(x['shares']) for x in items]
        assert len(items)==count
        hits=sum((amt/k).quantize(D(1),rounding=ROUND_HALF_UP)==int(x['filed']) for x,amt in zip(items,amounts))
        assert hits==exact
        print(a,'matches',hits,'of',count,'at divisor',k,'price times shares',sum(amounts),'filed',sum(int(x['filed']) for x in items))
    print('Original filings since Dec 2017 within 0.01 of ECB USD per EUR',len(periods)-len(excluded),'of',len(periods))


if __name__=='__main__':
    history=list(csv.DictReader((ROOT/'history.csv').open()))
    panel=list(csv.DictReader((ROOT/'panel.csv').open()))
    assert len(history)==84 and len({r['period'] for r in history})==75
    assert sum(r['form'].endswith('/A') for r in history)==9
    compare(history,panel)
    if len(sys.argv)==2:
        sets={}
        for r in history:
            a=r['accession']
            raw=(Path(sys.argv[1])/(a+'.txt')).read_bytes()
            assert hashlib.sha256(raw).hexdigest()==r['sha256']
            label,num,total,data=rows(raw)
            assert (label,num,total)==(r['amendment'],int(r['cover_rows']),int(r['cover_sum']))
            assert summarize(data)==(int(r['rows']),int(r['sum']))
            sets[a]=data
        for r in panel:
            assert sets[r['accession']][int(r['row'])-1]==(r['cusip'],int(r['shares']),int(r['filed']),'SH')
        assert all(x[1]!=y[1] for x,y in zip(sets['0001323255-16-000024'],sets['0001323255-16-000030']))
        print('All original files and price-panel positions verified')
    for r in history:
        ratios=[D(x['close'])*int(x['shares'])/int(x['filed'])/int(r['unit']) for x in panel if x['accession']==r['accession']]
        if not ratios:
            continue
        k=statistics.median(ratios)
        assert abs(k-D(r['median_ratio']))<=D('0.00000051')
        print(r['period'],r['accession'],len(ratios),r['median_ratio'],r['ecb_usd_per_eur'])
