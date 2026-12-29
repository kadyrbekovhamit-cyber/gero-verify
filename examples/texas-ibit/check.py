"""Reconcile TTSTC IBIT disclosures using exact cents and complete SEC submissions."""
from collections import Counter
from csv import DictReader
from hashlib import sha256
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

ROOT = Path(__file__).parent
IBIT = '46438F101'


def ledger(filename):
    with (ROOT / filename).open(encoding='utf-8') as f:
        return list(DictReader(f))


def compare(shares, field, cents):
    market = shares * cents
    return market, market - field * 100, market - field * 100_000


def key(node):
    return (node.tag.split('}')[-1], (node.text or '').strip(),
            tuple(sorted(node.attrib.items())), tuple(map(key, node)))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(folder, rec):
    raw = (folder / (rec['accession'] + '.txt')).read_bytes()
    require(sha256(raw).hexdigest() == rec['sha256'], 'Unexpected source bytes')
    cover, table = [ET.fromstring(x.strip()) for x in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    y, m, d = rec['period'].split('-')
    require(cover.findtext('.//{*}periodOfReport') == f'{m}-{d}-{y}', 'Period mismatch')
    require(cover.findtext('.//{*}submissionType') == rec['form'], 'Form mismatch')
    require(cover.findtext('.//{*}amendmentType') ==
            ('NEW HOLDINGS' if rec['form'].endswith('/A') else None), 'Label mismatch')
    require(len(table) == int(cover.findtext('.//{*}tableEntryTotal')), 'Count mismatch')
    total = sum(int(x.findtext('{*}value')) for x in table)
    require(total == int(cover.findtext('.//{*}tableValueTotal')), 'Total mismatch')
    focus = [r for r in table if r.findtext('{*}cusip') == IBIT]
    return Counter(map(key, table)), focus, total


def reconcile(before, after, new_key):
    require(after == before + Counter([new_key]), 'Expected a full repeat plus IBIT')


def replay(folder):
    latest, totals = {}, {}
    observations = {x['period']: x for x in ledger('marks.csv')}
    for r in ledger('filings.csv'):
        period = r['period']
        rows, focus, total = read(folder, r)
        if r['form'].endswith('/A'):
            require(len(focus) == 1, 'Missing IBIT addition')
            reconcile(latest[period], rows, key(focus[0]))
            print(period, 'repeated rows', sum(latest[period].values()),
                  'last table', total, 'if appended', totals[period] + total)
        elif period < '2026-06-30':
            require(not focus, 'Unexpected original IBIT row')
        if period >= '2026-06-30' or r['form'].endswith('/A'):
            require(len(focus) == 1, 'Expected one IBIT row')
            row = focus[0]
            mark = observations[period]
            require(not row.findtext('{*}putCall') and
                    row.findtext('.//{*}sshPrnamtType') == 'SH', 'Unexpected type')
            require(row.findtext('.//{*}sshPrnamt') == mark['shares'] and
                    row.findtext('{*}value') == mark['field'], 'Position mismatch')
        latest[period], totals[period] = rows, total
    require(set(latest) == set(observations), 'Incomplete series')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        replay(Path(sys.argv[1]))
    print('USD cents: market value, minus literal dollars, minus thousands scenario')
    for row in ledger('marks.csv'):
        print(row['period'], *compare(*(int(row[k]) for k in ('shares', 'field', 'close_cents'))))


def history_checks(folder=None):
    records = ledger('history.csv')
    require(Counter(x['form'] for x in records) ==
            {'13F-HR': 47, '13F-HR/A': 6, '13F-NT': 37}, 'Incomplete history')
    require(sum(int(x['ibit_hits']) for x in records) == 4, 'Unexpected CUSIP count')
    xml = [x for x in records if x['actual'] and x['type'] != 'legacy']
    counts = sum(x['actual'] != x['count'] for x in xml)
    totals = sum(x['field_sum'] != x['cover_value'] for x in xml)
    if folder:
        for r in xml:
            raw = (folder / (r['accession'] + '.txt')).read_bytes()
            require(sha256(raw).hexdigest() == r['sha256'], 'Changed filing')
            cover, table = [ET.fromstring(x.strip()) for x in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
            actual = (len(table), int(cover.findtext('.//{*}tableEntryTotal')),
                      int(cover.findtext('.//{*}tableValueTotal')),
                      sum(int(x.findtext('{*}value')) for x in table))
            require(actual == tuple(int(r[k]) for k in ('actual', 'count', 'cover_value', 'field_sum')),
                    r['accession'])
            if r['report_date'] in ('2023-03-31', '2024-06-30'):
                require(all(x.findtext('.//{*}sshPrnamtType') == 'SH' for x in table), 'Mixed quantities')
                qty = sum(int(x.findtext('.//{*}sshPrnamt')) for x in table)
                expected = qty if r['report_date'] == '2023-03-31' else (qty + 5) // 10
                require(expected == actual[2] != actual[3], 'Unexpected summary relation')
                print(r['report_date'], 'total shares', qty, 'cover', actual[2], 'value sum', actual[3])
    return len(xml), counts, totals


if __name__ == '__main__':
    print('XML forms, row count differences, sum differences',
          history_checks(Path(sys.argv[2]) if len(sys.argv) > 2 else None))
