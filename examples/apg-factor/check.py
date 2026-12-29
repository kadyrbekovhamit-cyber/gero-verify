"""Offline September 2026 13F reconciliation. Optional replay from original EDGAR files."""
import csv
import hashlib
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).parent
APPLE = '037833100'
APG = '0001434819'


def read(name):
    with (ROOT / name).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def rounded(x):
    return int(x.to_integral_value(rounding=ROUND_HALF_UP))


def reference(by_filer):
    # One vote per matching filer, never one per portfolio sleeve.
    votes = Counter(next(iter(s)) for s in by_filer.values() if len(s) == 1)
    if not votes:
        return None
    price, count = votes.most_common(1)[0]
    if count >= 3 and 2 * count > sum(votes.values()):
        return price, count


def sample():
    return [(int(x['row']), x['cusip'], int(x['shares']), int(x['value']), x['issuer'])
            for x in read('sample.csv')]


def peers():
    return [(x['cik'], int(x['row']), x['cusip'], int(x['shares']), int(x['value']))
            for x in read('refs.csv')]


def replay(folder):
    original, other = [], []
    wanted = {row[1] for row in sample()}
    for src in read('inputs.csv'):
        raw = (folder / (src['accession'] + '.txt')).read_bytes()
        if hashlib.sha256(raw).hexdigest() != src['sha256']:
            raise ValueError('Checksum mismatch ' + src['accession'])
        files = [ET.fromstring(part.split(b'</XML>')[0].strip())
                 for part in raw.split(b'<XML>')[1:]]
        cover, table = files[0], files[-1]
        if cover.findtext('.//{*}periodOfReport') not in ('09-30-2026','09/30/2026','2026-09-30'):
            raise ValueError('Unexpected date ' + src['accession'])
        if src['cik'] == APG:
            assert len(table) == int(cover.findtext('.//{*}tableEntryTotal')) == 489
            assert int(cover.findtext('.//{*}tableValueTotal')) == 39041983174
        for i, e in enumerate(table, 1):
            def field(key):
                return e.findtext('.//{*}' + key)
            if field('putCall') or field('sshPrnamtType') != 'SH':
                continue
            c = field('cusip')
            n, v = int(field('sshPrnamt')), int(field('value'))
            if src['cik'] == APG:
                original.append((i, c, n, v, field('nameOfIssuer')))
            elif c in wanted and n >= 1000 and v > 0:
                other.append((src['cik'], i, c, n, v))
    assert original == sample() and other == peers()
    print('Checked the 21 raw filings and both extracts.')


def reconcile():
    a = sample()
    assert len(a) == len({x[1] for x in a}) == 489
    assert sum(x[3] for x in a) == 39041983174
    prices = defaultdict(lambda: defaultdict(set))
    refs = peers()
    assert len({row[0] for row in refs}) == 20
    for cik, _, c, n, v in refs:
        assert cik != APG and n >= 1000 and v > 0
        prices[c][cik].add(rounded(D(v) * 100 / n))
    closes = {x['cusip']: D(x['last_close']) for x in read('closes.csv')}
    _, _, n, v, _ = next(x for x in a if x[1] == APPLE)
    factor = (closes[APPLE] * n / v).quantize(D('0.00001'), rounding=ROUND_HALF_UP)
    matches, excluded, residuals, checks = [], [], [], []
    for i, c, n, v, issuer in a:
        ref = reference(prices[c])
        if ref is None:
            excluded.append(c)
            continue
        cents, votes = ref
        usd = n * D(cents) / 100
        if c in closes:
            assert D(cents) / 100 == closes[c]
            checks.append(c)
        result = (i, c, issuer, n, v, cents, votes, usd, usd - v)
        if rounded(usd / factor) == v:
            matches.append(result)
        else:
            residuals.append(c)
    return factor, matches, excluded, residuals, checks


if __name__ == '__main__':
    if len(sys.argv) == 2:
        replay(Path(sys.argv[1]))
    factor, matches, excluded, residuals, checks = reconcile()
    print('Apple factor', factor, 'close checks', len(checks))
    print('Exact', len(matches), 'other', len(residuals), 'no majority', len(excluded))
    for label, data in [('All exact', matches), ('Without Apple', [x for x in matches if x[1] != APPLE]),
                        ('At least 10 votes', [x for x in matches if x[6] >= 10])]:
        print(label, len(data), 'reported', sum(x[4] for x in data),
              'benchmark', sum(x[7] for x in data), 'difference', sum(x[8] for x in data))
