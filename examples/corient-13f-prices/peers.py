"""Use the two SEC 13F ZIP files in chronological order. No extraction required."""
from collections import defaultdict
from pathlib import Path
import csv
import io
import statistics
import sys
import zipfile


def records(z, name):
    stream = z.open(next(k for k in z.namelist() if k.endswith(name + '.tsv')))
    return csv.DictReader(io.TextIOWrapper(stream, encoding='utf-8', errors='replace'),
                          delimiter='\t', quoting=csv.QUOTE_NONE)


with Path(__file__).with_name('medians.csv').open(encoding='utf-8') as f:
    panel = {r['CUSIP'].encode(): r for r in csv.DictReader(f)}
assert len(sys.argv) == 3
values = defaultdict(dict)
for file in sys.argv[1:]:
    with zipfile.ZipFile(file) as z:
        filers = {r['ACCESSION_NUMBER'].encode(): r['CIK'] for r in records(z, 'SUBMISSION')
                  if r['SUBMISSIONTYPE'] == '13F-HR' and r['PERIODOFREPORT'].upper() == '31-DEC-2025'
                  and int(r['CIK']) != 1948780}
        with z.open(next(k for k in z.namelist() if k.endswith('INFOTABLE.tsv'))) as f:
            header = next(f).rstrip().split(b'\t')
            assert header[4:10] == b'CUSIP FIGI VALUE SSHPRNAMT SSHPRNAMTTYPE PUTCALL'.split()
            for line in f:
                if line[:20] not in filers:
                    continue
                x = line.split(b'\t')
                if x[4] not in panel or x[9] or x[8] != b'SH':
                    continue
                amount, shares = int(x[6]), int(x[7])
                if shares <= 0 or amount <= 1000:
                    continue
                d, cik = values[x[4]], filers[x[0]]
                if cik not in d or amount > d[cik][0]:
                    d[cik] = amount, amount / shares
for k, row in panel.items():
    assert len(values[k]) == int(row['Peers'])
    assert statistics.median(x[1] for x in values[k].values()) == float(row['Median'])
print('Verified every peer count and median directly from two SEC bulk files.')
