"""Extract observations from SEC submissions. Run python3 replay.py DATA inside the example."""
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = Path(sys.argv[1])
tables = defaultdict(list)
targets = {'35527': r'854231107|863667101|STANDEX|STRYKER',
           '1273087': r'G0593M107|046353108|ASTRA\s*ZENE'}
separate = {'0000950123-16-017029':'form13fInfoTable.xml', '0001273087-20-000017':'MMLLC.xml'}


def raw(name, url):
    b = (DATA/name).read_bytes()
    tables['sources'].append([name, url, hashlib.sha256(b).hexdigest()])
    return b


def val(e, key):
    return ' '.join((e.findtext('.//{*}' + key) or '').split())


def parse(h):
    k, d, a, url = (h[f] for f in ('cik','period','accession','url'))
    prefix = [k, d, a]
    if a in separate:
        pieces = [raw(a+'_'+n, url.rsplit('/',1)[0]+'/'+n) for n in ('primary_doc.xml', separate[a])]
    else:
        b = raw('raw/'+a+'.txt', url)
        assert a.encode() in b[:1400]
        pieces = [p.strip() for p in re.findall(rb'<XML>(.+?)</XML>', b, re.S)]
        if not pieces:
            lines = b.decode('latin1').splitlines()
            hits = [x for x in lines if re.search(targets[k],x,re.I)]
            tagged = [x for x in hits if re.search(r'\b(PUT|CALL)\b',x,re.I)]
            tables['legacy'].append(prefix+[len(hits),len(tagged)])
            return
    cover, tab = map(ET.fromstring, pieces)
    report = val(cover,'reportCalendarOrQuarter')
    if report:
        assert report == d[5:]+'-'+d[:4], (a,d,report)
    rows, stocks = [], defaultdict(list)
    for i,e in enumerate(tab, 1):
        c, name, cls, kind, side, mgr, disc = [val(e,x) for x in
             ('cusip','nameOfIssuer','titleOfClass','sshPrnamtType','putCall','otherManager','investmentDiscretion')]
        q,v = int(val(e,'sshPrnamt')), int(val(e,'value'))
        rows.append([i,c,name,cls,kind,side,q,v,disc,mgr])
        if not side and kind=='SH' and q>0:
            stocks[c].append((i,q,v))
    counts = [0]*3
    for i,c,name,cls,kind,side,q,v,disc,mgr in rows:
        if not side:
            continue
        candidates = stocks[c]
        comparable = len(candidates)==1 and q>0 and kind=='SH'
        j,n,w = candidates[0] if len(candidates)==1 else ('','','')
        result = ['', '']
        if comparable:
            diff = abs(v*n-w*q)
            result = [int(2*diff>q+n), int(w>0 and 10*diff>q*w)]
            counts = [counts[0]+1,counts[1]+result[0],counts[2]+result[1]]
        out = prefix+[i,c,name,cls,kind,side,q,v,disc,mgr,j,n,w]+result
        if k=='35527' or c in ('G0593M107','046353108') or d=='2026-09-30':
            tables['options'].append(out)
    tables['xml'].append(prefix+[val(cover,'amendmentType'),val(cover,'tableEntryTotal'),len(rows),
                           val(cover,'tableValueTotal'),sum(r[7] for r in rows),
                           sum(bool(r[5]) for r in rows),*counts])


for h in csv.DictReader((ROOT/'jobs.csv').open()):
    parse(h)
for name, keys in {
    'sources':'file url sha256',
    'xml':'cik date accession amendment declared_count count declared_value sum options pairs disjoint over10',
    'legacy':'cik date accession target_lines tagged_lines',
    'options':'cik date accession row cusip issuer class kind side quantity value discretion manager stock_row stock_quantity stock_value disjoint over10'
}.items():
    p = ROOT/(name+'.csv')
    records = [keys.split()] + [list(map(str, r)) for r in tables[name]]
    if '--write' in sys.argv:
        with p.open('w', newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(records)
    assert records == list(csv.reader(p.open())), name
    print(name,len(records)-1)
