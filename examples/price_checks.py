"""Reproduce seven selected Form 13F comparisons from the SEC XML tables."""
import argparse
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

# One-based row, CUSIP, manager, symbol, USD close on 2026-09-30,
# alternative quote label and price. See price-checks.md for sources.
CASES = {
    'pru': [
        (108, '008492100', '14', 'ADC', '66.81', 'Aug28', '73.20'),
        (109, '008492100', '3', 'ADC', '66.81', 'Aug28', '73.20'),
        (654, '148929102', '14', 'CAVA', '54.10', 'Aug28', '66.94'),
        (1718, '464287176', '14', 'TIP', '104.04', 'Aug28', '106.94'),
        (3633, 'G4660A103', '14', 'HSHP', '17.37', 'Sep30_NOK', '170.20'),
    ],
    'tfc': [
        (1887, '33740F805', '12', 'FIXD', '41.27', 'Aug31', '42.82'),
        (5275, '96924N100', '12', 'WLDN', '73.88', 'Aug31', '87.95'),
    ],
}
HASHES = {
    'pru': '2b38a806fe2306579a9e1209381271b1c7f9b42acb6dc980c6b248c78e197a66',
    'tfc': '5f67854a61d28032fa4d2ab8626ec44be493a113493a6ccb2a841460c87ad730',
}


def rounded(shares, quote):
    return int((Decimal(quote) * shares).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def evaluate(row, case):
    index, cusip, manager, symbol, close, label, other = case
    if (row.findtext('{*}cusip') != cusip or
            (row.findtext('{*}otherManager') or '').strip() != manager or
            row.findtext('.//{*}sshPrnamtType') != 'SH' or
            row.find('{*}putCall') is not None):
        raise ValueError(f'Unexpected security or manager at row {index}')
    shares = int(row.findtext('.//{*}sshPrnamt'))
    value = int(row.findtext('{*}value'))
    base = rounded(shares, close)
    # The NOK scenario tests numerical equality only. No currency conversion.
    alternative = rounded(shares, other)
    return index, symbol, shares, value, base, value - base, label, alternative


def read(folder, key):
    data = (Path(folder) / (key + '.xml')).read_bytes()
    if sha256(data).hexdigest() != HASHES[key]:
        raise ValueError(f'{key}.xml differs from the SEC snapshot')
    rows = ET.fromstring(data).findall('{*}infoTable')
    return [evaluate(rows[case[0]-1], case) for case in CASES[key]]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', help='Directory containing pru.xml and tfc.xml')
    args = parser.parse_args()
    print('file row symbol shares filed_USD close_value_USD difference_USD scenario scenario_value')
    for name in CASES:
        results = read(args.folder, name)
        for item in results:
            print(name, *item)
        print(name, 'August sample difference in USD',
              sum(x[5] for x in results if x[6].startswith('Aug')))
