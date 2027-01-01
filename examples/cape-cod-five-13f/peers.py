"""Rebuild per-security medians from the six SEC archives (Sep 2024 through Feb 2026 filing windows)."""
import csv,io,zipfile,sys,statistics,datetime as dt,collections,hashlib
from pathlib import Path

dates='2024-09-30 2024-12-31 2025-03-31 2025-06-30 2025-09-30 2025-12-31'.split()
def tab(z,t):
    return csv.DictReader(io.TextIOWrapper(z.open(next(n for n in z.namelist() if n.endswith(t+'.tsv'))),encoding='utf-8',errors='replace'),delimiter='\t',quoting=csv.QUOTE_NONE)
def calc(files,ids):
    g=collections.defaultdict(dict)
    for fn in files:
        z=zipfile.ZipFile(fn)
        print(fn,hashlib.sha256(Path(fn).read_bytes()).hexdigest(),flush=True)
        sub={}
        for r in tab(z,'SUBMISSION'):
            if r['SUBMISSIONTYPE']!='13F-HR' or int(r['CIK'])==1054646:continue
            d=dt.datetime.strptime(r['PERIODOFREPORT'],'%d-%b-%Y').date().isoformat()
            if d in dates:sub[r['ACCESSION_NUMBER'].encode()]=(d,int(r['CIK']))
        with z.open(next(n for n in z.namelist() if n.endswith('INFOTABLE.tsv'))) as f:
            for line in f:
                t=line.split(b'\t',10)
                if t[4] not in ids or t[0] not in sub or t[8]!=b'SH' or t[9]:continue
                v,n=map(int,t[6:8])
                if v<10000 or n<=0:continue
                d,k=sub[t[0]]
                group=g[d,t[4]]
                group[k]=max(group.get(k,(0,0)),(v,n))
    with open('median.csv','w') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('date cusip managers median within_1pct'.split())
        for d in dates:
            for c in sorted(ids):
                a=[v/n for v,n in g[d,c].values()]
                m=statistics.median(a) if a else 0
                w.writerow([d,c.decode(),len(a),format(m,'.6f'),sum(abs(x/m-1)<=.01 for x in a)])
if __name__=='__main__':
    calc(sys.argv[1:],{r['cusip'].encode() for r in csv.DictReader(open('positions.csv'))})
