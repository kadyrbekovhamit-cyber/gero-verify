"""Older Mizuho Securities USA identifier. Preserve units as submitted."""
from replay import read,write,sha256,Path,sys,re,ET,overlap
from collections import Counter

def old(b):
    entries=int(re.search(rb'Entry Total:\s+([\d]+)',b,re.I)[1])
    t=[]
    for line in b.splitlines():
        m=re.search(rb'([\d,]+)\s+([\d,]+)\s+(?:SH|PRN)\s+(?:(?:PUT|CALL)\s+)?SOLE\s+([\d,]+)\s*$',line,re.I)
        if m:
            t.append(tuple(int(x.replace(b',',b'')) for x in m.groups()))
    return entries,t

def run(folder):
    out=[]
    sep=[]
    for h in reversed(read('earlier')):
        b=(folder/(h['accession']+'.txt')).read_bytes()
        kind='original'
        if b'<XML>' in b:
            fmt='xml'
            c,r=[ET.fromstring(x.strip()) for x in re.findall(rb'<XML>(.*?)</XML>',b,re.S)]
            assert c.findtext('.//{*}cik').lstrip('0')=='1513006'
            kind=c.findtext('.//{*}amendmentType') or 'original'
            entries=int(c.findtext('.//{*}tableEntryTotal'))
            data=[{n.tag.split('}')[-1]:(n.text or '').strip() for n in e.iter() if len(n)==0} for e in r]
            if h['period']=='2024-09-30':
                sep.append(data)
            t=[(int(d['value']),int(d['sshPrnamt']),sum(int(d[k]) for k in ['Sole','Shared','None'])) for d in data]
        else:
            fmt='text'
            if h['form'].endswith('/A'):
                assert re.search(rb'\[X\] is a restatement',b,re.I)
                kind='RESTATEMENT'
            entries,t=old(b)
        out.append(dict(period=h['period'],accession=h['accession'],kind=kind,format=fmt,
                        cover_entries=entries,parsed=len(t),voting_equals_value=sum(v==u for v,q,u in t),
                        voting_equals_qty=sum(q==u for v,q,u in t),sha256=sha256(b).hexdigest()))
    print('2024-09-30 identical rows',overlap(*sep))
    write('earlier_history',out)

if __name__=='__main__':
    run(Path(sys.argv[1]))
