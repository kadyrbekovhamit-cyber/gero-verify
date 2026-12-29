"""Check three SEC tables as multisets. Run without arguments for the offline arithmetic."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET


def read_table(path, record):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != record['sha256']:
        raise ValueError(f'Unexpected source bytes in {path}')
    cover, table = [ET.fromstring(p.strip()) for p in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    if (cover.findtext('.//{*}amendmentType') or '') != record['kind']:
        raise ValueError('Unexpected amendment type')
    if cover.findtext('.//{*}periodOfReport') != record.get('report_date', '03-31-2024'):
        raise ValueError('Unexpected period')
    rows = Counter()
    for row in table:
        # Keep the full path, including each voting authority field, and multiplicity.
        def key(node):
            return (node.tag.split('}')[-1], (node.text or '').strip(),
                    tuple(sorted(node.attrib.items())), tuple(map(key, node)))
        rows[key(row)] += 1
    count = len(table)
    dollars = sum(int(row.findtext('{*}value')) for row in table)
    if count != int(cover.findtext('.//{*}tableEntryTotal')) or dollars != int(cover.findtext('.//{*}tableValueTotal')):
        raise ValueError('Mismatch within submission')
    if count != int(record['rows']) or dollars != int(record['total']):
        raise ValueError('Mismatch with ledger')
    msft = [r for r in table if r.findtext('{*}cusip') == '594918104' and not r.findtext('{*}putCall')]
    shares = sum(int(r.findtext('.//{*}sshPrnamt')) for r in msft)
    if 'msft' in record and shares != int(record['msft']):
        raise ValueError('Unexpected Microsoft share count')
    print('Microsoft excluding options', shares,
          sum(int(r.findtext('{*}value')) for r in msft))
    return rows


def addition(previous, current):
    if previous - current or (current - previous).total() != 1:
        raise ValueError('Expected every previous row and one addition')
    row = next(iter(current - previous))
    fields = {item[0]: item[1] for item in row[-1]}
    return fields['cusip'], fields['otherManager'], int(fields['value'])


def replay(folder=None):
    with Path(__file__).with_name('quarter.csv').open() as stream:
        ledger = list(csv.DictReader(stream))
    totals = [int(r['total']) for r in ledger]
    previous = None
    for i, record in enumerate(ledger):
        if i and totals[i] - totals[i-1] != int(record['added_usd']):
            raise ValueError('Unexpected change')
        if folder:
            table = read_table(Path(folder) / (record['accession'] + '.txt'), record)
            if i:
                change = addition(previous, table)
                print('Added', change)
                if change != (record['added_cusip'], record['manager'], int(record['added_usd'])):
                    raise ValueError('Unexpected addition')
            previous = table
    return sum(totals), totals[-1], sum(totals[:-1])


if __name__ == '__main__':
    print('Append, last table, difference:', replay(sys.argv[1] if len(sys.argv) > 1 else None))
