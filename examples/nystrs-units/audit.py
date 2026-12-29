"""Offline NYSTRS unit comparison. Python 3.10+. Optional full EDGAR replay."""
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


def extract(folder):
    ny, reference, history = [], [], []
    wanted = defaultdict(set)
    for h in read('history.csv'):
        raw = original(folder, h)
        if h['xml'] != '1':
            continue
        n, v, rows = parse(raw)
        assert (n, v) == (h['rows'], h['value'])
        history.append([h['period'], h['accession'], n, len(rows), v,
                        sum(int(x[-1]) for x in rows), sum(int(x[-2]) for x in rows),
                        sum(int(x[-1]) == 0 for x in rows)])
        if h['filed'] < CHANGE:
            continue
        assert h['form'] == '13F-HR'
        assert h['period'].replace('-', '').encode() in raw[:500]
        for i, c, name, kind, opt, shares, val in rows:
            assert kind == 'SH' and not opt
            ny.append([h['period'], i, c, name, shares, val])
            wanted[h['period']].add(c)
    for j, s in enumerate(read('sources.csv'), 1):
        raw = original(folder, s)
        assert s['period'].replace('-', '').encode() in raw[:500]
        assert s['cik'].encode() in raw[:1800] and int(s['cik']) != 314969
        for i, c, _, kind, opt, shares, val in parse(raw)[2]:
            if c in wanted[s['period']] and kind == 'SH' and not opt and int(shares) >= 1000 and int(val) > 0:
                reference.append([j, i, c, shares, val])
    return ny, reference, history


def compare():
    panel = defaultdict(lambda: defaultdict(set))
    sources = read('sources.csv')
    for r in read('peers.csv.gz'):
        s = sources[int(r['source'])-1]
        cents = nearest(int(r['value']) * 100, int(r['shares']))
        panel[s['period'], r['cusip']][s['cik']].add(cents)
    sums, details = [], []
    positions = defaultdict(list)
    for r in read('positions.csv'):
        positions[r['period']].append(r)
    for h in read('history.csv'):
        if h['filed'] < CHANGE:
            continue
        period = h['period']
        rows = positions[period]
        total = sum(int(r['value']) for r in rows)
        assert len(rows) == int(h['rows'])
        comp = scaled = dollars = strong = 0
        for r in rows:
            price, votes = consensus(panel[period, r['cusip']])
            match = 'no_quote'
            if price is not None:
                comp += 1
                cents, filed = price * int(r['shares']), int(r['value'])
                k, u = nearest(cents, 100000) == filed, nearest(cents, 100) == filed
                scaled += k
                dollars += u
                strong += k and votes >= 10
                match = 'both' if k and u else 'thousands' if k else 'dollars' if u else 'neither'
            details.append([period, r['row'], price, votes, match])
        sums.append([period, h['filed'], len(rows), h['value'], total, comp, scaled, dollars, strong])
    return sums, details


def check(file, keys, rows, build):
    if build:
        write(file, keys, rows)
    assert [list(r.values()) for r in read(file)] == [
        ['' if v is None else str(v) for v in row] for row in rows], file


if __name__ == '__main__':
    build = '--build' in sys.argv
    if len(sys.argv) > 1:
        ny, peers, history = extract(Path(sys.argv[1]))
        check('xml-history.csv', 'period accession entries counted cover sum quantity zeros', history, build)
        check('positions.csv', 'period row cusip issuer shares value', ny, build)
        check('peers.csv.gz', 'source row cusip shares value', peers, build)
    summary, details = compare()
    check('quarters.csv', 'period filed rows cover sum comparable thousands dollars ten_plus', summary, build)
    check('matches.csv', 'period row cents votes result', details, build)
    for row in summary:
        print(*row)
    print('Totals:', *(sum(row[i] for row in summary) for i in [2, 5, 6, 7]))
