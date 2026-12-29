"""Offline SG Americas unit comparison. Python 3.10+. Optional full EDGAR replay."""
import csv
import gzip
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent
CHANGE = '2023-01-03'


def read(file):
    opener = gzip.open if file.endswith('.gz') else open
    with opener(ROOT / file, 'rt', newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def write(file, keys, rows):
    opener = gzip.open if file.endswith('.gz') else open
    with opener(ROOT / file, 'wt', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(keys.split())
        w.writerows(rows)


def nearest(x, divisor):
    """Exact half-up for nonnegative integer inputs."""
    return (2 * x + divisor) // (2 * divisor)


def consensus(by_cik):
    counts = Counter(next(iter(s)) for s in by_cik.values() if len(s) == 1)
    if counts:
        cents, votes = counts.most_common(1)[0]
        if votes >= 3 and 2 * votes > sum(counts.values()):
            return cents, votes
    return None, 0


def original(path, source):
    raw = (path / (source['accession'] + '.txt')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source['sha256']
    assert source['accession'].encode() in raw[:1500]
    return raw


def parse(raw):
    cover, table = (ET.fromstring(s.strip()) for s in re.findall(rb'<XML>(.*?)</XML>', raw, re.S))
    def get(node, field):
        return (node.findtext('.//{*}' + field) or '').strip()
    positions = []
    for i, r in enumerate(table, 1):
        positions.append((i, *(get(r, key) for key in (
            'cusip', 'nameOfIssuer', 'sshPrnamtType', 'putCall', 'sshPrnamt', 'value'))))
    return get(cover, 'tableEntryTotal'), get(cover, 'tableValueTotal'), positions


import json
from decimal import Decimal


def legacy(raw):
    for l in raw.decode('latin1').splitlines():
        if len(l) > 75 and 'SOLE' in l[73:86] and 'Issuer' not in l:
            # Some fields run together. Keep the fixed width boundary.
            yield (l[38:47].strip(), int(l[47:60]), Decimal(l[60:69]),
                   l[69:l.index('SOLE')].strip().title())


APPLE = {'037833100','037833950','037833900'}


def separated(q, v, n, w):
    # Closed intervals for (value +/- 0.5) divided by quantity.
    return 2 * abs(n*v - q*w) > n + q


def build(folder):
    panel, details, history = defaultdict(lambda: defaultdict(set)), [], []
    wanted = defaultdict(set)
    apple = []
    files = {r['period']: r for r in read('lists.csv')}
    for h in read('filings.csv'):
        raw = original(folder / 'raw', h)
        d, a = h['period'], h['accession']
        if b'<XML>' not in raw:
            old = list(legacy(raw))
            assert old
            history.append([d, a, 'text', '', len(old), '', sum(v for _,v,_,_ in old),
                            sum(bool(side) for _,_,_,side in old)])
            for c,v,q,side in old:
                if c in APPLE:
                    apple.append([d,a,c,side or 'unmarked',q,v])
            continue
        n, v, rows = parse(raw)
        for i,c,_,kind,side,q,val in rows:
            if c in APPLE:
                apple.append([d,a,c,side or 'unmarked',q,val])
        history.append([d, a, 'xml', n, len(rows), v, sum(int(i[-1]) for i in rows),
                        sum(bool(i[4]) for i in rows)])
        if h['filed'] < CHANGE:
            continue
        assert h['form'] == '13F-HR' and d.replace('-', '').encode() in raw[:500]
        assert int(n) == len(rows) and int(v) == history[-1][-2]
        f = folder / files[d]['file']
        refs = json.loads(f.with_suffix('.json').read_text())
        assert refs['sha256'] == files[d]['sha256'] == hashlib.sha256(f.read_bytes()).hexdigest()
        stocks = defaultdict(list)
        for j,c,_,kind,o,q,v in rows:
            if not o and kind == 'SH' and int(q) > 0:
                stocks[c].append((j, int(q), int(v)))
        for i,c,name,kind,opt,q,val in rows:
            assert opt in ('', 'Call', 'Put') and kind in ('SH', 'PRN')
            assert int(q) >= 0 and int(val) >= 0
            base, page = c, ''
            status = 'as_filed'
            if opt:
                match = refs['options'].get(c)
                if match and match[1] == opt:
                    base, side, pg, page = match
                    status = 'option_code'
                else:
                    base, status = '', 'unresolved'
            if base and kind == 'SH':
                wanted[d].add(base)
            pair = stocks[base] if opt and base else []
            other = pair[0][0] if len(pair) == 1 and int(q) > 0 else ''
            details.append([d, i, opt or kind, int(q), int(val), status, page, other, base])
    for j, s in enumerate(read('sources.csv'), 1):
        raw = original(folder / 'raw', s)
        d = s['period']
        assert d.replace('-', '').encode() in raw[:500] and s['cik'].encode() in raw[:1800]
        assert int(s['cik']) != 1313360
        for i,c,_,kind,opt,q,v in parse(raw)[2]:
            if c in wanted[d] and kind == 'SH' and not opt and int(q) >= 1000 and int(v) > 0:
                panel[d,c][s['cik']].add(nearest(int(v)*100,int(q)))
    compact = []
    for *data, base in details:
        d = data[0]
        cents, votes = consensus(panel[d,base]) if data[2] != 'PRN' else (None,0)
        compact.append([*data, cents, votes, 'AAPL' if base == '037833100' else ''])
    return history, compact, apple


def summarize(rows):
    sums = defaultdict(lambda: [0]*10)
    by_row = {(r['period'], r['row']): r for r in rows}
    assert len(by_row) == len(rows)
    for r in rows:
        d, group = r['period'], r['bucket']
        q, v = int(r['quantity']), int(r['filed_value'])
        counted = r['identifier'] == 'option_code'
        amounts = [1, v, counted, 0, 0, 0, 0, 0]
        if r['cents'] and q:
            product = q * int(r['cents'])
            k = nearest(product, 100000) == v
            u = nearest(product, 100) == v
            amounts[3:] = [1, k, u, not (k or u), product]
        other = r['stock_row']
        gap = False
        if other:
            stock = by_row[d,other]
            assert stock['bucket'] == 'SH' and group in ('Call','Put')
            gap = separated(q,v,int(stock['quantity']),int(stock['filed_value']))
        amounts.extend([bool(other), gap])
        sums[d,group] = [x+y for x,y in zip(sums[d,group],amounts)]
    return [[d,g,*values] for (d,g),values in sorted(sums.items())]


def check(file, keys, rows, generate):
    if generate:
        write(file, keys, rows)
    assert [list(r.values()) for r in read(file)] == [
        ['' if v is None else str(v) for v in row] for row in rows], file


if __name__ == '__main__':
    generate = '--build' in sys.argv
    if len(sys.argv) > 1:
        history, compact, apple = build(Path(sys.argv[1]))
        check('apple.csv', 'period accession code side quantity filed_value', apple, generate)
        check('history.csv', 'period accession format declared rows cover sum explicit_options', history, generate)
        check('rows.csv.gz', 'period row bucket quantity filed_value identifier pdf_page stock_row cents votes example', compact, generate)
    rows = read('rows.csv.gz')
    summary = summarize(rows)
    check('quarters.csv', 'period bucket rows filed_sum option_codes comparable thousands dollars neither benchmark_cents pairs separated', summary, generate)
    for bucket in ('SH','Call','Put','PRN'):
        group = [r[2:] for r in summary if r[1] == bucket]
        print(bucket, 'totals', [sum(z) for z in zip(*group)], 'latest', group[-1])
    print('All checks passed')
