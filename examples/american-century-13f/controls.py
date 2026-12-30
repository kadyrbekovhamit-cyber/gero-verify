"""Check public comparison pages without including their HTML in the repository."""
from audit import load,save,Path,sha256,re,unescape,sys

def cells(data):
    for row in re.findall('<tr.*?</tr>',data.decode(),re.S):
        yield [unescape(z.strip()) for z in re.sub('<[^>]*>','|',row).split('|') if z.strip()]

def control(root):
    first=(root/'the13.html').read_bytes()
    second=(root/'dis.html').read_bytes()
    a={x[2]:int(x[3].replace(',','')) for x in cells(first) if len(x)>=6 and re.fullmatch(r'[A-Z0-9]{9}',x[2]) and re.fullmatch('[0-9,]+',x[3])}
    b={}
    for line in cells(second):
        if len(line)<6 or 'More' not in line:
            continue
        pairs=re.findall(r'2026Q([23]): ([0-9,]+) shares',' '.join(line))
        if pairs:
            b.setdefault(line[0],[]).append({k:int(n.replace(',','')) for k,n in pairs})
    records=[]
    for r in load('comparison'):
        symbol=r['symbol']
        item=b[symbol][0] if symbol and len(b.get(symbol,[]))==1 else {}
        records.append(dict(cusip=r['cusip'],symbol=symbol,the13_q3=a.get(r['cusip'],''),
                            disclosery_q2=item.get('2',''),disclosery_q3=item.get('3','')))
    save('controls',records)
    save('secondary',[dict(site='https://the13f.com/filings/0000748054/2026-09-30/',sha256=sha256(first).hexdigest()),
                     dict(site='https://disclosery.com/funds/american-century-companies-inc-748054/2026q3',sha256=sha256(second).hexdigest())])
if __name__=='__main__':
    control(Path(sys.argv[1]))
