"""Verify the option comparisons without network access. All prices in original quote units."""
from csv import DictReader
from decimal import Decimal as D
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT/(name+'.csv')).open() as f:
        return list(DictReader(f))


def split(q, v, us, local):
    """Exact whole units with a nonzero local component, subject to the 100-unit screen."""
    if not local or us == local:
        return None
    n, rem = divmod(v-q*us, local-us)
    if rem or n <= 0 or n > q or n % 100 or (q-n) % 100:
        return None
    assert (q-n)*us+n*local == v
    return int(n)


def results():
    prices = {(p['date'],p['cusip']): p for p in read('prices')}
    for r in read('options'):
        if not (r['date'].startswith('2026') and
                (r['cik']=='35527' or r['cusip']=='G0593M107' or r['over10']=='1')):
            continue
        p = prices[r['date'],r['cusip']]
        assert p['currency']=='USD' and r['kind']=='SH'
        q,v,us,local = map(D,(r['quantity'],r['value'],p['close'],p['local_close'] or 0))
        gap = v-q*us
        n = split(q,v,us,local)
        test = 'US' if gap==0 else 'mixed' if n else 'unresolved'
        if n == q:
            test = 'local'
        yield dict(date=r['date'],cik=r['cik'],row=r['row'],ticker=p['us'],side=r['side'],
                   quantity=q,filed=v,usd_close=us,usd_reference=q*us,difference=gap,
                   second=p['foreign'],unit=p['unit'],local_close=p['local_close'],
                   implied_local_quantity=n if n else '',match=test)


if __name__ == '__main__':
    rows = list(results())
    assert [{k:str(v) for k,v in r.items()} for r in rows] == read('comparisons')
    for cik in ['35527','1273087']:
        for month in ['03','06','09']:
            group = [r for r in rows if r['date'][5:7]==month and r['cik']==cik]
            if cik=='1273087':
                group = [r for r in group if r['ticker']=='AZN']
            print(cik, month, *(sum(r[k] for r in group) for k in ('filed','usd_reference','difference')))
    print('September Millennium',Counter(r['match'] for r in rows
          if r['cik']=='1273087' and r['date']=='2026-09-30'))
