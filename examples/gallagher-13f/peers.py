"""Rebuild comparison prices. Pass the SEC Jun-Aug 2025 and Mar-May 2026 zip paths, in order."""
import collections, csv, statistics, sys, zipfile, io
from pathlib import Path
root=Path(__file__).resolve().parent
def records(z,name):
    return csv.DictReader(io.TextIOWrapper(z.open(next(x for x in z.namelist() if x.endswith(name+'.tsv'))), encoding='utf-8',errors='replace'),delimiter='\t',quoting=csv.QUOTE_NONE)
def calc(path,acc,period):
    q=[x for x in csv.DictReader((root/'rows.csv').open()) if x['accession']==acc]
    base=collections.Counter((x['cusip'],int(x['value_raw']),int(x['shares']),x['discretion'])for x in q)
    prices={x['cusip'].encode():{} for x in q}
    with zipfile.ZipFile(path) as z:
        managers={x['ACCESSION_NUMBER'].encode():int(x['CIK']) for x in records(z,'SUBMISSION') if x['SUBMISSIONTYPE']=='13F-HR' and x['PERIODOFREPORT'].upper()==period}
        assert managers[acc.encode()]==1527781
        with z.open(next(x for x in z.namelist() if x.endswith('INFOTABLE.tsv')))as f:
            next(f)
            for raw in f:
                s=raw.split(b'\t')
                if s[0] not in managers or s[4] not in prices or s[8]!=b'SH' or s[9]:continue
                v,n=map(int,s[6:8])
                cik=managers[s[0]]
                if s[0]==acc.encode():
                    base[(s[4].decode(),v,n,s[10].decode())]-=1
                g=prices[s[4]]
                if cik!=1527781 and v>=10000 and n>0 and (cik not in g or v>g[cik][0]):
                    g[cik]=v,v/n
    assert not any(base.values())
    for x in q:
        g=prices[x['cusip'].encode()]
        m=statistics.median(t[1]for t in g.values()) if g else 0
        yield [acc,x['row'],x['cusip'],len(g),f'{m:.10f}']
if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(["accession","row","cusip","filers","median"])
    w.writerows(calc(sys.argv[1],'0001085146-25-005267','30-JUN-2025'))
    w.writerows(calc(sys.argv[2],'0001527781-26-000002','31-MAR-2026'))
