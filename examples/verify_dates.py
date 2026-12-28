"""Replay the expanded checks using downloaded SEC files and the two CSVs."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from price_checks import HASHES, rounded


def records(file):
    with Path(__file__).with_name(file).open(newline='') as source:
        return list(csv.DictReader(source))


def check_row(row, case, cusip, manager, comparisons):
    def field(key):
        return (row.findtext('.//{*}' + key) or '').strip()

    if (field('cusip') != cusip or field('otherManager') != manager
            or field('sshPrnamtType') != 'SH' or row.find('{*}putCall') is not None):
        raise ValueError(f"Instrument mismatch at row {case['row']}")
    n, v = int(field('sshPrnamt')), int(field('value'))
    if (n, v) != (int(case['shares']), int(case['reported'])):
        raise ValueError(f"Quantity or value mismatch at row {case['row']}")
    for price, gap in comparisons:
        if v - rounded(n, case[price]) != int(case[gap]):
            raise ValueError(f"Incorrect {gap} at row {case['row']}")


def checked_bytes(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f'Unexpected snapshot for {path}')
    return raw


def prudential(folder):
    root = ET.fromstring(checked_bytes(folder / 'pru.xml', HASHES['pru']))
    cases = records('prudential-dates.csv')
    ids = {r['cusip'] for r in cases}
    rows = {i: row for i, row in enumerate(root.findall('{*}infoTable'), 1)
            if row.findtext('{*}cusip') in ids and row.find('{*}putCall') is None
            and row.findtext('.//{*}sshPrnamtType') == 'SH'}
    if sorted(rows) != sorted(int(c['row']) for c in cases):
        raise ValueError('Incomplete or repeated row selection')
    for c in cases:
        check_row(rows[int(c['row'])], c, c['cusip'], c['manager'],
                  [('aug28', 'gap_aug28'), ('sep30', 'gap_sep30')])
    matches = [c for c in cases if int(c['gap_aug28']) == 0]
    return len(rows), len(matches), sum(int(c['gap_sep30']) for c in matches)


def truist(folder):
    for c in records('truist-fixd.csv'):
        raw = checked_bytes(folder / (c['period'] + '.txt'), c['sha256'])
        tables = [ET.fromstring(x.strip()) for x in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
        table, = [x for x in tables if x.tag.split('}')[-1] == 'informationTable']
        row = table.findall('{*}infoTable')[int(c['row']) - 1]
        check_row(row, c, '33740F805', '12',
                  [('prior_close', 'gap_prior'), ('end_close', 'gap_end')])
        yield c['period'], int(c['gap_prior']), int(c['gap_end'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    print('Prudential rows, matches, difference USD', *prudential(args.folder))
    print('Truist period, previous month gap, quarter gap USD')
    for result in truist(args.folder):
        print(*result)
