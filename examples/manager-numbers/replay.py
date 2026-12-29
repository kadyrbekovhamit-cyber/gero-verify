"""Reconstruct a narrow manager-number screen from full SEC text submissions."""
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
PRU = '1137774'
LATEST = '2026-09-30'
CODES = {'14', '134', '234', '15'}


def get(node, name):
    return (node.findtext('.//{*}' + name) or '').strip()


def selected(cik, token, ids):
    candidates = {'10'} if cik == PRU else CODES
    return token in candidates and token not in ids


def parse(raw, cik, date, form):
    parts = re.findall(rb'<XML>(.*?)</XML>', raw, re.S)
    details = []
    if parts:
        cover, table = [ET.fromstring(p.strip()) for p in parts]
        ids = {get(m, 'sequenceNumber') for m in cover.findall('.//{*}otherManager2')}
        assert len(ids) == int(get(cover, 'otherIncludedManagersCount'))
        assert len(table) == int(get(cover, 'tableEntryTotal'))
        kind = get(cover, 'amendmentType')
        counts = Counter()
        for i, row in enumerate(table, 1):
            key = get(row, 'otherManager')
            if selected(cik, key, ids):
                counts[key] += 1
                if date == LATEST:
                    details.append([cik, str(i), key, get(row, 'cusip'), get(row, 'value')])
        return ['xml', kind, ' '.join(sorted(ids)), str(len(table)), str(sum(counts.values()))], details

    text = raw.decode('latin-1')
    kind = ''
    if form.endswith('/A'):
        assert re.search(r'(?i)(?:\[x\s*\]|\*)\s*is a restatement', text)
        kind = 'RESTATEMENT'
    # Legacy layout. Only screen literal numeric runs after discretion.
    codes = re.findall(r'\b(?:DEFINED|DFND|OTHER|OTR|SOLE)\s+([\d,]+)', text, re.I)
    ids = set()
    if cik == PRU:
        block = re.split('List of Other Included Managers:', text, flags=re.I)[1]
        ids = set(re.findall(r'^(\d+)[ \t]+', block.split('<PAGE>')[0][:950], re.M))
        declared = int(re.search(r'Number of Other Included Managers:\s*(\d+)', text, re.I)[1])
        assert len(ids) == declared, (date, ids, declared)
        if not form.endswith('/A'):
            assert len(codes) == int(re.search(r'Table Entry Total:\s*([0-9,]+)', text, re.I)[1].replace(',', ''))
    matches = sum(selected(cik, key, ids) for key in codes)
    return ['text', kind, ' '.join(sorted(ids)), str(len(codes)), str(matches)], details


def reconstruct(rows, folder):
    result, details = [], []
    for cik, accession, form, date, filed, url, *_ in rows:
        raw = (folder / (accession + '.txt')).read_bytes()
        assert accession.encode() in raw[:3000]
        fields, hits = parse(raw, cik, date, form)
        result.append([cik, accession, form, date, filed, url, hashlib.sha256(raw).hexdigest(), *fields])
        details.extend(hits)
    return result, details


def read(name):
    with (BASE / name).open() as stream:
        return list(csv.reader(stream))[1:]


if __name__ == '__main__':
    filings = read('filings.csv')
    rows = read('september.csv')
    if len(sys.argv) > 1:
        assert reconstruct(filings, Path(sys.argv[1])) == (filings, rows)
    for cik in ['1126328', PRU]:
        originals = [f for f in filings if f[0] == cik and f[2] == '13F-HR']
        matches = [f for f in originals if int(f[-1])]
        latest = [r for r in rows if r[0] == cik]
        assert len({f[3] for f in originals}) == len(originals) == 100
        assert len(latest) == int(max(originals, key=lambda r: r[3])[-1])
        print(cik, len(matches), min(f[3] for f in matches), len(latest), sum(int(r[-1]) for r in latest))
