"""Run from this directory. Optional path to the SEC submissions, named <accession>.txt."""
import csv, re, sys, hashlib, collections
from pathlib import Path
import xml.etree.ElementTree as ET


def load(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))


def parsed(raw):
    if b'<XML>' not in raw:
        text = raw.decode('latin1')
        t = text.split('<TABLE>')[-1].split('</TABLE>')[0]
        entries = re.findall(r'\s([A-Z0-9]{6,9})\s+([\d,]+)\s+([\d,]+)\s+SH\b',t)
        assert len(entries) == len(re.findall(r'\sSH\s', t))
        count = re.search(r'(?i)entry total\s*:?\s*([\d,]+)',text)[1]
        value = (re.search(r'(?i)value total\s*:?\s*([\d,]+)',text) or ['',''])[1]
        return [count,value,len(entries),sum(int(v.replace(',','')) for _,v,_ in entries),'','',''], []
    h,t = [ET.fromstring(s.strip()) for s in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    rows = [tuple((c.tag.split('}')[-1], c.text) for c in x.iter() if not len(c)) for x in t]
    def field(key):
        return h.findtext('.//{*}'+key) or ''
    return [field('tableEntryTotal'),field('tableValueTotal'),len(rows),sum(int(dict(x)['value']) for x in rows),
            field('reportCalendarOrQuarter'),field('amendmentType'),hashlib.sha256(repr(rows).encode()).hexdigest()],rows


def history(index, root):
    for rec in sorted(index, key=lambda x:(x['reportDate'],x['filingDate'],x['accessionNumber'])):
        a = rec['accessionNumber']
        raw = (root/(a+'.txt')).read_bytes()
        metrics,rows = parsed(raw)
        common = len(set(rows)&set(target)) if rows else ''
        quantities = lambda data:collections.Counter(tuple((k,v) for k,v in r if k!='value') for r in data)
        matched = sum((quantities(rows)&quantities(target)).values()) if rows else ''
        if rec['reportDate'].startswith('2025-'):
            assert rows == target
        link = 'https://www.sec.gov/Archives/edgar/data/1054646/'+a.replace('-','')+'/'+a+'.txt'
        yield [rec['reportDate'],rec['filingDate'],rec['form'],a,*metrics,common,matched,hashlib.sha256(raw).hexdigest(),link]


pos = load('positions')
target = [tuple(r.items()) for r in pos]
assert len(pos)==len(set(target))==305 and len({r['cusip'] for r in pos})==189
assert sum(int(r['value']) for r in pos)==1092018428
if __name__=='__main__':
    h=load('history')
    assert len({r['accessionNumber'] for r in h})==len(h)==84
    assert len({r['reportDate'] for r in h})==76
    y=[x for x in h if x['reportDate'].startswith('2025-')]
    assert len(y)==4 and {r['form'] for r in y}=={'13F-HR'}
    assert all(r['TableHash']==hashlib.sha256(repr(target).encode()).hexdigest() for r in y)
    assert [int(r['Summary'])-int(r['Sum']) for r in y]==[-1090926410,9458859513,9458859513,0]
    if len(sys.argv)>1:
        assert [list(map(str,r)) for r in history(h,Path(sys.argv[1]))]==[list(x.values()) for x in h]
        print('All 84 sources match')
    print('76 periods, 305 identical entries in each of four 2025 tables')
    peers=load('median')
    for d in sorted({r['date'] for r in peers}):
        g={r['cusip']:float(r['median']) for r in peers if r['date']==d and int(r['managers'])>=10}
        checks=[abs(int(x['value'])/int(x['sshPrnamt'])/g[x['cusip']]-1) for x in pos if x['cusip'] in g]
        print(d,len(checks),'comparable, within 0.1%',sum(x<=.001 for x in checks))
    q=load('tested')
    assert len(q)==305
    for i,(r,t) in enumerate(zip(pos,q),1):
        assert int(t['row'])==i and r['cusip']==t['cusip']
        assert abs(float(t['implied'])-int(r['value'])/int(r['sshPrnamt']))<.000001
    direct=[r for r in q if r['mapping']=='identifier']
    dates=list(q[0])[5:]
    assert len(direct)==294 and len({r['cusip'] for r in direct})==181
    assert [sum(abs(float(r[d]))<=0.1 for r in direct) for d in dates]==[290,8,4,2,4,4]
    assert len({r['cusip'] for r in direct if abs(float(r[dates[0]]))<=0.1})==179
    assert sum(int(x['value']) for x,r in zip(pos,q) if r in direct and abs(float(r[dates[0]]))<=0.1)==1081735781
    assert sum(bool(r[dates[0]]) for r in q)==304
    print('290 of 294 match Sep 2024 across 179 distinct identifiers')
