"""Run with the ten SEC archive paths in any order, then diff the output CSVs."""
from pathlib import Path
import csv
from collections import Counter
from datetime import datetime
from hashlib import sha256
from io import TextIOWrapper
import sys
from zipfile import ZipFile


def member(z, stem):
    name, = [x for x in z.namelist() if x.upper().endswith(stem + '.TSV')]
    return z.open(name)


def records(z, stem):
    with TextIOWrapper(member(z, stem), encoding='utf-8-sig', errors='replace') as f:
        yield from csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)


def scan(path, seen):
    with ZipFile(path) as z:
        sub = {r['ACCESSION_NUMBER'].encode(): r for r in records(z, 'SUBMISSION')
               if r['SUBMISSIONTYPE'] == '13F-HR'}
        assert not seen.intersection(sub)
        seen.update(sub)
        dates = [datetime.strptime(x['FILING_DATE'], '%d-%b-%Y').date() for x in sub.values()]
        summary = {r['ACCESSION_NUMBER'].encode(): r for r in records(z, 'SUMMARYPAGE')}
        totals = {k: [0, 0, 0, 0] for k in sub}
        with member(z, 'INFOTABLE') as f:
            columns = next(f).strip().split(b'\t')
            assert columns[6] == b'VALUE' and columns[10] == b'INVESTMENTDISCRETION'
            for line in f:
                key = line[:20]
                if key not in totals:
                    continue
                fields = line.split(b'\t', 11)
                assert key == fields[0]
                v = int(fields[6])
                values = totals[key]
                values[0] += 1
                values[1] += v
                if fields[10] == b'OTR':
                    values[2] += 1
                    values[3] += v
    hits = []
    stats = Counter()
    for key, (n, amount, otr, value) in totals.items():
        if key not in summary or not n:
            continue
        h = summary[key]
        count_gap = n - int(h['TABLEENTRYTOTAL'])
        value_gap = amount - int(h['TABLEVALUETOTAL'])
        stats['tested'] += 1
        stats['with_otr'] += int(otr > 0)
        if count_gap == otr and otr > 0:
            x = sub[key]
            hits.append([x['FILING_DATE'], x['PERIODOFREPORT'], key.decode(), x['CIK'],
                         n, n-count_gap, otr, amount, amount-value_gap, value])
    return [min(dates), max(dates), sha256(path.read_bytes()).hexdigest(), len(sub),
            stats['tested'], stats['with_otr'], len(hits)], hits


def write(name, header, rows):
    with open(name + '.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        w.writerows(sorted(rows))


if __name__ == '__main__':
    assert len(sys.argv) == 11
    batches, matches, ids = [], [], set()
    for arg in sys.argv[1:]:
        batch, hits = scan(Path(arg), ids)
        batches.append(batch)
        matches.extend(hits)
        print(batch, flush=True)
    write('batches', 'FirstFiled LastFiled ArchiveSHA256 Originals Tested WithOTR Matches', batches)
    write('matches', 'Filed Period Accession CIK Rows SummaryRows OTRRows RowSum SummaryValue OTRValue', matches)
