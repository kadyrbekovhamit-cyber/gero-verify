"""Compare three quarter-end snapshots with observed public page values."""
import csv
import sys
from pathlib import Path

from reconcile import read_table

# Trading Journl totals and non-option MSFT share counts, December 29, 2026.
OBSERVED = {
    '12-31-2023': (2269562553468, 247891670),
    '03-31-2024': (3738746102362, 366561354),
    '06-30-2024': (1292343304803, 122759769),
}


def compare(folder=None):
    with Path(__file__).with_name('comparison.csv').open() as f:
        data = list(csv.DictReader(f))
    gaps = []
    shares = []
    for date, page in OBSERVED.items():
        records = [r for r in data if r['report_date'] == date]
        if folder:
            for r in records:
                read_table(Path(folder) / (r['accession'] + '.txt'), r)
        values = [(int(r['total']), int(r['msft'])) for r in records]
        last = values[-1]
        expected = last if date == '06-30-2024' else tuple(map(sum, zip(*values)))
        if page != expected:
            raise ValueError(f'Unexpected comparison for {date}')
        gaps.append(page[0] - last[0])
        shares.append(last[1])
    return gaps, shares[2] - shares[1], OBSERVED['06-30-2024'][1] - OBSERVED['03-31-2024'][1]


if __name__ == '__main__':
    print('Quarter gaps and March-June MSFT changes (tables, page)', compare(*sys.argv[1:]))
