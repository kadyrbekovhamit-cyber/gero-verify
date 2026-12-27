"""Check a saved Douglas County excess funds table offline. See sale-overage.md."""
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import sys

HEADERS = ['Sale Date', 'Delinquent Taxpayer Name', 'Parcel Number', 'Years Open',
           'Purchaser', 'Sale Price', 'Overage', 'Claimed']


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.table = self.row = self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            if self.table is not None:
                raise ValueError('Nested tables require review')
            self.table = []
        elif self.table is not None:
            if tag == 'tr':
                self.row = []
            elif tag in ('td', 'th'):
                self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if self.table is None:
            return
        if tag in ('td', 'th'):
            self.row.append(' '.join(''.join(self.cell).split()))
            self.cell = None
        elif tag == 'tr':
            self.table.append(self.row)
            self.row = None
        elif tag == 'table':
            self.tables.append(self.table)
            self.table = None


def usd(text):
    if not re.fullmatch(r'\$(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)\.[0-9]{2}', text):
        raise ValueError('Unexpected USD field')
    return Decimal(text[1:].replace(',', ''))


def audit(page):
    parser = Tables()
    parser.feed(page)
    parser.close()
    matches = [t for t in parser.tables if t and t[0] == HEADERS]
    if len(matches) != 1 or len(matches[0]) < 2:
        raise ValueError('Expected one populated table with the documented headers')
    rows = matches[0][1:]
    flags = []
    missing = 0
    for index, row in enumerate(rows, 1):
        if len(row) != len(HEADERS):
            raise ValueError(f'Check column count in data row {index}')
        if row[6] == 'NONE':
            missing += 1
            continue
        price, overage = usd(row[5]), usd(row[6])
        if overage > price:
            flags.append(dict(date=row[0], parcel=row[2], price=row[5], overage=row[6],
                              claimed=row[7], difference_usd=str(overage - price)))
    return dict(rows=len(rows), compared=len(rows)-missing, missing=missing, flags=flags)


if __name__ == '__main__':
    print(json.dumps(audit(Path(sys.argv[1]).read_text(encoding='utf-8')), indent=2))
