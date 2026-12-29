"""Recreate numeric snapshots from saved public InsiderFinance HTML. No browser session required."""
import html
from decimal import Decimal
from hashlib import sha256
import re
from pathlib import Path
import sys
from replay import write, tables

def capture(june,sept):
    frames=tables()
    out=[]
    pages=[]
    url='https://www.insiderfinance.io/institutions/funds/mizuho-securities-usa-llc-812291'
    for path,date,pair,site in [(june,'2026-06-30',frames[4:6],url+'/2026-q2'),
                                 (sept,'2026-09-30',frames[6:8],url)]:
        raw=Path(path).read_bytes()
        doc=raw.decode()
        # The public chart exposes exact dollars. The headline is rounded.
        total=int(re.search('"cik":"0000812291","period":"'+date+'","value":([0-9]+)',doc)[1])
        pages.append(dict(period=date,url=site,history_dollars=total,sha256=sha256(raw).hexdigest()))
        lines=re.findall(r'<tr.*?</tr>',doc,re.S)[1:]
        assert len(lines)==100
        for i,line in enumerate(lines,1):
            cells=[html.unescape(z.strip()) for z in re.sub('<[^>]*>','|',line).split('|') if z.strip()]
            sym,side,name,q,v=cells[:5]
            codes={d['cusip'] for a in pair for d in a if d['nameOfIssuer']+' · '+d['titleOfClass']==name}
            if len(codes)!=1:
                assert date=='2026-06-30' and i==40 and codes=={'92939UAR7','92939UAP1'}
                continue
            assert v[-1]=="M"
            out.append(dict(period=date,rank=i,symbol=sym if ' · ' not in sym else '',cusip=codes.pop(),
                            side='' if side=='Shares' else side,site_qty=int(q.replace(',','')),
                            site_value_rounded=int(Decimal(v[1:-1])*1000000)))
    write('observed',out)
    write('pages',pages)

if __name__=='__main__':
    capture(*sys.argv[1:])
