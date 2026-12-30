"""Verify the three source submissions from local SEC .txt downloads."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET

def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def parse(filing):
    path = Path(sys.argv[1]) / (filing['Accession'] + '.txt')
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == filing['SHA256'], path
    cover, table = [ET.fromstring(x.strip()) for x in re.findall(rb'<XML>(.*?)</XML>', raw, re.S)]
    assert cover.findtext('.//{*}amendmentType', '') == filing['Type']
    managers = {m.findtext('{*}sequenceNumber'):m.findtext('.//{*}name')
                for m in cover.findall('.//{*}otherManager2')}
    quantities, values, rows = Counter(), Counter(), Counter()
    total = 0
    for row in table:
        fields = {x.tag.split('}')[-1]:(x.text or '').strip() for x in row.iter() if not len(x)}
        rows[tuple(sorted(fields.items()))] += 1
        total += int(fields['value'])
        if fields.get('putCall') or fields['sshPrnamtType'] != 'SH':
            continue
        quantities[fields['cusip']] += int(fields['sshPrnamt'])
        values[fields['cusip']] += int(fields['value'])
    assert len(table) == int(cover.findtext('.//{*}tableEntryTotal')) == int(filing['Rows'])
    assert total == int(cover.findtext('.//{*}tableValueTotal'))
    return managers, quantities, values, rows, total

if __name__ == '__main__':
    a, b, c = [parse(f) for f in read('history') if f['Period'] in ('2025-09-30','2025-12-31')]
    assert a[0] == b[0] == c[0] and len(a[0]) == 17
    common = a[3] & b[3]
    assert sum(common.values()) == 32846
    assert sum(n*int(dict(r)['value']) for r,n in common.items()) == 1669066341394
    assert a[4] + b[4] == 3338148926198
    for version in (a,b):
        assert [dict(r)['cusip'] for r in version[3]-common] == ['762544104']
    for row in read('sensitivity'):
        if row['Test'] not in ('same sign','opposite'):
            continue
        k = row['CUSIP']
        assert a[1][k] == b[1][k] == int(row['Q3_original']) == int(row['Q3_amended'])
        assert a[2][k] == b[2][k] == int(row['AmendedValue'])
        assert c[1][k] == int(row['Q4_single']) and c[2][k] == int(row['Q4Value'])
    print('SEC source checks passed')
