"""Reconcile one complete EDGAR Form 13F-HR submission. No network access."""
import argparse
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET


def required(node, path):
    value = node.findtext(path)
    if not value or not value.strip():
        raise ValueError(f"Missing field: {path}")
    return value.strip()


def signature(node):
    """Preserve every field, including attributes and nested voting authority."""
    return (node.tag, tuple(sorted(node.attrib.items())), (node.text or '').strip(),
            tuple(signature(child) for child in node))


def reconcile(cover, table):
    rows = table.findall('./{*}infoTable')
    expected = int(required(cover, './/{*}tableEntryTotal'))
    if not rows or len(rows) != expected:
        raise ValueError(f"Expected {expected} rows, found {len(rows)}")
    reported = int(required(cover, './/{*}tableValueTotal'))
    buckets = {'OTR': Counter(), 'DFND': Counter()}
    total = 0
    for row in rows:
        amount = int(required(row, './{*}value'))
        total += amount
        code = required(row, './{*}investmentDiscretion')
        if code in buckets:
            # Exclude only the top-level discretion element. Do not combine lots.
            fields = tuple(signature(x) for x in row if x.tag.split('}')[-1] != 'investmentDiscretion')
            key = amount, tuple(sorted(row.attrib.items())), fields
            buckets[code][key] += 1
    pairs = buckets['DFND'] & buckets['OTR']
    one_side = sum(key[0] * count for key, count in pairs.items())
    gap = total - reported
    return dict(rows=len(rows), cover=reported, table=total, gap=gap,
                otr=sum(buckets['OTR'].values()), pairs=sum(pairs.values()),
                one_side=one_side, residual=gap - one_side)


def read_submission(path):
    data = Path(path).read_bytes()
    docs = [ET.fromstring(x.strip()) for x in re.findall(rb'<XML>(.*?)</XML>', data, re.S)]
    cover, = [x for x in docs if x.tag.split('}')[-1] == 'edgarSubmission']
    table, = [x for x in docs if x.tag.split('}')[-1] == 'informationTable']
    return cover, table


def price_check(row, close):
    if row.find('{*}putCall') is not None or required(row, './/{*}sshPrnamtType') != 'SH':
        raise ValueError('Price check requires shares without an option designation')
    n = int(required(row, './/{*}sshPrnamt'))
    value = int(required(row, './{*}value'))
    benchmark = int((Decimal(close) * n).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    return dict(shares=n, value=value, benchmark=benchmark, difference=benchmark-value)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('filings', nargs='+')
    parser.add_argument('--compare', nargs=2, metavar=('ONE_BASED_ROW', 'CLOSE'))
    args = parser.parse_args()
    for path in args.filings:
        cover, table = read_submission(path)
        result = reconcile(cover, table)
        result['period'] = required(cover, './/{*}periodOfReport')
        result['file'] = Path(path).name
        if args.compare:
            index, close = args.compare
            if not 1 <= int(index) <= result['rows']:
                parser.error('Row number outside table')
            row = table.findall('./{*}infoTable')[int(index)-1]
            result['price_check'] = dict(cusip=required(row, './{*}cusip'), **price_check(row, close))
        print(json.dumps(result), flush=True)
